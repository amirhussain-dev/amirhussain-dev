import streamlit as st
import pandas as pd
from monitor import sample
st.set_page_config(layout='wide')
st.title('Pulse Watch')
st.caption('Server machine · one-second samples · 100% per CPU core in the process table')
live=st.toggle('Live monitoring',True)
sort=st.selectbox('Rank processes by',['CPU %','RAM MiB','I/O MiB/s'])
@st.fragment(run_every=3 if live else None)
def panel():
    stats,rows=sample()
    history=st.session_state.setdefault('history',[])
    history.append(dict(stats,time=pd.Timestamp.now()))
    del history[:-60]
    for c,(k,v) in zip(st.columns(4),stats.items()):
        c.metric(k,v if v is not None else 'Unavailable',border=True)
    df=pd.DataFrame(history).set_index('time')
    a,b=st.columns(2)
    a.line_chart(df.iloc[:,:2])
    b.line_chart(df.iloc[:,2:])
    if rows:
        ranked=pd.DataFrame(rows).sort_values(sort,ascending=False)
        if stats['CPU %']>=80 or stats['Memory %']>=85:
            key='CPU %' if stats['CPU %']>=80 else 'RAM MiB'
            st.warning(f"High {key}. Largest observed consumer: {ranked.sort_values(key).iloc[-1]['Application']}")
        st.dataframe(ranked,hide_index=True)
        st.download_button('Save process snapshot',ranked.to_csv(index=False),'processes.csv',on_click='ignore')
panel()
