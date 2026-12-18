from rates import *
from streamlit.testing.v1 import AppTest
df=pd.read_csv('quotes.csv')
df.loc[0,'hours']=0
assert len(clean(df))==71
net,rank,q=compare(pd.Series([10,20,30,40,50]),300,10,20,10)
assert net==25 and rank==40 and q.iloc[1]==300
a=AppTest.from_file('app.py',default_timeout=15).run()
assert not a.exception and a.metric
