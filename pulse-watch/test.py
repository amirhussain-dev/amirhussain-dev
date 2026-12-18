from monitor import *
assert rate(0,2097152,2)==1 and rate(1,0,1) is None
stats,rows=sample(.15)
assert 0<=stats['CPU %']<=100 and any(r['PID']==ps.Process().pid for r in rows)
from streamlit.testing.v1 import AppTest
app=AppTest.from_file('app.py',default_timeout=15).run()
assert not app.exception and len(app.metric)==4
