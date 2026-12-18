from fastapi.testclient import TestClient
from main import app,os
import tempfile
with tempfile.TemporaryDirectory() as tmp:
    os.environ.update(DAYBOOK_KEY='test',DAYBOOK_PATH=tmp+'/test.sqlite')
    c=TestClient(app)
    url='/life?start=2026-01-01&end=2026-01-03'
    assert c.get(url).status_code in (401,403)
    c.headers['Authorization']='Bearer test'
    day='/days/2026-01-02'
    data=dict(sleep_hours=8,exercise_minutes=20,pages=14,commits=2)
    assert c.put(day,json=data).status_code==200
    assert c.put(day,json=dict(data,sleep_hours=25)).status_code==422
    c.put(day,json=dict(data,pages=40))
    result=c.get(url).json()
    assert result['totals']['pages']==40 and result['missing_days']==2
    assert c.delete(day).status_code==204 and c.get(url).json()['days']==[]
