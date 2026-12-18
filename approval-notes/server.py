import sqlite3,sys,uuid,time,json,os
from pathlib import Path
from typing import Literal
from mcp.server.fastmcp import FastMCP
mcp=FastMCP('Approval Notes')
path=Path(os.getenv('NOTES_DB',Path(__file__).with_name('notes.sqlite')))
def connect():
    db=sqlite3.connect(path)
    db.row_factory=sqlite3.Row
    db.executescript("""
    CREATE TABLE IF NOT EXISTS notes(id TEXT PRIMARY KEY,body TEXT,rev INTEGER);
    CREATE TABLE IF NOT EXISTS queue(ticket TEXT PRIMARY KEY,action TEXT,id TEXT,body TEXT,rev INTEGER,expires REAL,state TEXT);
    """)
    return db

@mcp.tool()
def list_notes()->list[dict]:
    """List approved local notes only."""
    with connect() as db:
        return [dict(row) for row in db.execute('SELECT * FROM notes')]

@mcp.tool()
def propose(action:Literal['create','edit','delete'],note_id:str='',body:str='')->str:
    """Request a change. A local human must approve it separately."""
    if action not in ('create','edit','delete') or len(body)>5000 or (action!='delete' and not body.strip()):
        raise ValueError('Invalid request')
    ticket=uuid.uuid4().hex
    with connect() as db:
        if action=='create':
            note_id=uuid.uuid4().hex
            rev=0
        else:
            row=db.execute('SELECT rev FROM notes WHERE id=?',(note_id,)).fetchone()
            if not row:
                raise ValueError('Unknown note')
            rev=row[0]
        db.execute('INSERT INTO queue VALUES(?,?,?,?,?,?,?)',(ticket,action,note_id,body if action!='delete' else '',rev,time.time()+900,'pending'))
    return ticket

def decide(ticket,approve):
    with connect() as db:
        db.execute('BEGIN IMMEDIATE')
        q=db.execute("SELECT * FROM queue WHERE ticket=? AND state='pending'",(ticket,)).fetchone()
        if not q or q['expires']<time.time():
            raise ValueError('Unknown, expired or already reviewed')
        if approve:
            args=(q['id'],q['rev'])
            if q['action']=='create':
                db.execute('INSERT INTO notes VALUES(?,?,1)',(q['id'],q['body']))
            else:
                cur=db.execute('DELETE FROM notes WHERE id=? AND rev=?',args) if q['action']=='delete' else db.execute('UPDATE notes SET body=?,rev=rev+1 WHERE id=? AND rev=?',(q['body'],*args))
                if cur.rowcount!=1:
                    raise ValueError('Stale proposal')
        db.execute('UPDATE queue SET state=? WHERE ticket=?',('approved' if approve else 'rejected',ticket))

if __name__=='__main__':
    if sys.argv[1:]==['review']:
        with connect() as db:
            rows=db.execute("SELECT q.*,n.body AS current FROM queue q LEFT JOIN notes n ON n.id=q.id WHERE state='pending' AND expires>? ORDER BY expires",(time.time(),)).fetchall()
        for row in rows:
            print(json.dumps(dict(row),ensure_ascii=True,indent=2))
            answer=input('Type approve, reject or press Enter to skip > ')
            if answer in ('approve','reject'):
                decide(row['ticket'],answer=='approve')
    else:
        mcp.run(transport='stdio')
