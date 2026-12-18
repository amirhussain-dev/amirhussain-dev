import datetime as dt
import os,secrets,sqlite3
from pathlib import Path
from fastapi import FastAPI,Depends,HTTPException
from fastapi.security import HTTPBearer
from pydantic import BaseModel,Field,ConfigDict

auth=HTTPBearer()
def require(token=Depends(auth)):
    key=os.getenv('DAYBOOK_KEY')
    if not key or not secrets.compare_digest(token.credentials.encode(),key.encode()):
        raise HTTPException(401,'Invalid access key')

app=FastAPI(title='Daybook',dependencies=[Depends(require)])
class Entry(BaseModel):
    model_config=ConfigDict(extra='forbid',allow_inf_nan=False)
    sleep_hours:float=Field(ge=0,le=24)
    exercise_minutes:int=Field(ge=0,le=1440)
    pages:int=Field(ge=0,le=100000)
    commits:int=Field(ge=0,le=100000)

def database():
    con=sqlite3.connect(os.getenv('DAYBOOK_PATH',Path(__file__).with_name('daily.sqlite')))
    con.row_factory=sqlite3.Row
    con.execute('CREATE TABLE IF NOT EXISTS days(day TEXT PRIMARY KEY,sleep_hours REAL,exercise_minutes INTEGER,pages INTEGER,commits INTEGER)')
    try:
        with con:
            yield con
    finally:
        con.close()

@app.put('/days/{day}')
def save(day:dt.date,entry:Entry,db=Depends(database)):
    db.execute('INSERT OR REPLACE INTO days VALUES (?,?,?,?,?)',(day.isoformat(),entry.sleep_hours,entry.exercise_minutes,entry.pages,entry.commits))
    return entry

@app.get('/life')
def summary(start:dt.date,end:dt.date,db=Depends(database)):
    if not 0<=(end-start).days<=365:
        raise HTTPException(422,'Choose 1 to 366 days')
    rows=[dict(r) for r in db.execute('SELECT * FROM days WHERE day BETWEEN ? AND ? ORDER BY day',(start.isoformat(),end.isoformat()))]
    return dict(days=rows,missing_days=(end-start).days+1-len(rows),
                mean_sleep_hours=sum(r['sleep_hours'] for r in rows)/len(rows) if rows else None,
                totals={k:sum(r[k] for r in rows) for k in ['exercise_minutes','pages','commits']})

@app.delete('/days/{day}',status_code=204)
def remove(day:dt.date,db=Depends(database)):
    if not db.execute('DELETE FROM days WHERE day=?',(day.isoformat(),)).rowcount:
        raise HTTPException(404,'Day not found')
