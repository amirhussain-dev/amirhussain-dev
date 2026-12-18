import asyncio,tempfile
from pathlib import Path
import server as s

def blocked(ticket):
    try:
        s.decide(ticket,True)
    except ValueError:
        return
    raise AssertionError('Change unexpectedly approved')

with tempfile.TemporaryDirectory() as tmp:
    s.path=Path(tmp)/'test.db'
    assert {t.name for t in asyncio.run(s.mcp.list_tools())}=={'list_notes','propose'}
    ticket=s.propose('create',body='draft')
    assert not s.list_notes()
    s.decide(ticket,True)
    blocked(ticket)
    key=s.list_notes()[0]['id']
    old=s.propose('delete',key)
    s.decide(s.propose('edit',key,'final'),True)
    blocked(old)
    rejected=s.propose('delete',key)
    s.decide(rejected,False)
    blocked(rejected)
    expired=s.propose('delete',key)
    with s.connect() as db:
        db.execute('UPDATE queue SET expires=0 WHERE ticket=?',(expired,))
    blocked(expired)
    assert s.list_notes()[0]['body']=='final'
    s.decide(s.propose('delete',key),True)
    assert not s.list_notes()
