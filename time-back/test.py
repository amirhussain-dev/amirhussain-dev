from streamlit.testing.v1 import AppTest
a=AppTest.from_file('app.py',default_timeout=15).run()
assert not a.exception and a.metric[0].value=='3.71'
a.slider[0].set_value(100).run()
assert a.metric[1].value=='2'
a.multiselect[0].set_value([]).run()
assert a.metric[0].value=='0.00'
