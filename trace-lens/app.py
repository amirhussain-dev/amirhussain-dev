import streamlit as st
import pandas as pd
from pathlib import Path
from telemetry import read
st.set_page_config(page_title='Trace Lens',layout='wide')
st.title('Trace Lens')
file=st.sidebar.file_uploader('Stream events · JSONL')
if not file:
    st.info('Example traces · upload a log to inspect your own runs.')
rows,bad=read(file or Path(__file__).with_name('demo.jsonl').read_text().splitlines())
if bad:
    st.warning(f'Skipped {bad} invalid events')
if not rows:
    st.stop()
df=pd.DataFrame(rows)
df['timestamp']=pd.to_datetime(df.timestamp,utc=True,format='mixed')
for key in ['model','status']:
    selection=st.sidebar.multiselect(key,df[key].unique())
    if selection:
        df=df[df[key].isin(selection)]
for col,key,val in zip(st.columns(4),['Requests','Failure rate','P95 latency','Mean quality'],
    [len(df),f"{(df.status=='error').mean():.1%}",f"{df.duration_ms.quantile(.95):,.0f} ms",
     f"{df.score.mean():.2f}" if df.score.count() else 'Unrated']):
    col.metric(key,val,border=True)
st.subheader('First chunk vs full response · ms')
st.line_chart(df.set_index('timestamp')[['first_ms','duration_ms']])
st.dataframe(df.groupby('model').agg(requests=('id','size'),median_ms=('duration_ms','median'),quality=('score','mean'),rated=('score','count')))
st.subheader('Run inspector')
term=st.text_input('Find a run ID or parent ID')
if term:
    df=df[df.id.eq(term)|df.get('parent',pd.Series(index=df.index,dtype=str)).eq(term)]
st.dataframe(df.sort_values('timestamp',ascending=False),hide_index=True)
st.download_button('Export selection',df.to_json(orient='records',lines=True,date_format='iso'),'events.jsonl')
