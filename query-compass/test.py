from planner import *
from streamlit.testing.v1 import AppTest
assert parse('top 2 regions by sales in 2026')==(None,'region',2026,2)
assert parse('orders and revenue')[0] is None
p=Plan(measure='revenue',dimension='region',year=2026,limit=1)
assert run(p)==[dict(category='Dhaka',revenue=1100)]
assert compile_query(p,True)[0].count('%s')==3
for d in ['month','product','region','overall']:
    assert sum(r['units'] for r in run(Plan(measure='units',dimension=d)))==8
try:
    Plan(measure='DROP TABLE',dimension='month')
    assert False
except ValueError:
    pass
a=AppTest.from_file('app.py',default_timeout=10).run()
assert a.warning and not a.code
a.selectbox[0].select('revenue').run()
a.button[0].click().run()
assert not a.exception and len(a.code)==2
