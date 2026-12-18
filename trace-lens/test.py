from telemetry import observe,read
from io import StringIO
from streamlit.testing.v1 import AppTest
log=StringIO()
assert list(observe(['secret','!'],'x',log,lambda s:1))==['secret','!']
def broken():
    yield 'hi'
    raise TimeoutError()
try:
    list(observe(broken(),'y',log))
except TimeoutError:
    pass
it=observe(['ok'],'z',log)
next(it)
it.close()
assert 'secret' not in log.getvalue()
rows,bad=read(log.getvalue().splitlines()+['bad'])
assert bad==1 and [r['status'] for r in rows]==['ok','error','cancelled']
app=AppTest.from_file('app.py',default_timeout=15).run()
assert not app.exception and app.metric[0].value=='24'
