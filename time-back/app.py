import streamlit as st
import pandas as pd
from pathlib import Path
st.title('Time Back')
st.caption('Turn a screen-time log into a weekly plan.')
sample=Path(__file__).with_name('week.csv')
upload=st.sidebar.file_uploader('Screen time · CSV')
st.sidebar.download_button('Get example CSV',sample.read_bytes(),'week.csv')
if not upload:
    st.info('Sample week · enter your own minutes in the table below or upload a CSV.')
try:
    raw=pd.read_csv(upload or sample)[['date','app','minutes']]
    raw=st.data_editor(raw,num_rows='dynamic',hide_index=True)
    raw.date=pd.to_datetime(raw.date,format='%Y-%m-%d',errors='coerce')
    raw.minutes=pd.to_numeric(raw.minutes,errors='coerce')
    raw.app=raw.app.astype('string').str.strip().replace('',pd.NA)
    if raw.empty or raw.isna().any().any() or (raw.minutes<0).any() or (raw.groupby('date').minutes.sum()>1440).any():
        raise ValueError()
except (KeyError,ValueError,UnicodeError):
    st.error('Use date (YYYY-MM-DD), app and nonnegative minutes. Total per day must be at most 1440.')
    st.stop()
apps=sorted(raw.app.unique())
chosen=st.multiselect('Apps to reduce',apps,default=apps)
cut=st.slider('Reduction target %',0,100,30)
goal=st.selectbox('Use saved time for',['Portfolio project','Reading','Exercise','Custom goal'])
duration=st.number_input('Hours per completed goal',.25,value={'Portfolio project':20.,'Reading':6.,'Exercise':.5,'Custom goal':1.}[goal],step=.25)
daily=raw.assign(target=raw.minutes.where(raw.app.isin(chosen),0)).groupby('date').target.sum()
weekly=daily.mean()*7*cut/100/60
a,b=st.columns(2)
a.metric('Hours saved per week',f'{weekly:.2f}',border=True)
b.metric('Whole goals in four weeks',int(weekly*4/duration),border=True)
st.caption(f'Based on {len(daily)} logged days. Projections assume these days are representative and saved time is fully reused.')
plan=pd.DataFrame({'Logged minutes':daily,'Target minutes':daily*(1-cut/100),'Reclaimed minutes':daily*cut/100})
st.line_chart(plan[['Logged minutes','Target minutes']])
st.dataframe(plan)
st.download_button('Download daily plan',plan.to_csv(),'plan.csv')
