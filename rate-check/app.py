import streamlit as st
import pandas as pd
from pathlib import Path
from rates import clean,compare
st.title('Rate Check')
st.caption('Compare a freelance project with similar quotes in one currency.')
sample=Path(__file__).with_name('quotes.csv')
file=st.sidebar.file_uploader('Peer quotes CSV')
st.sidebar.download_button('Download CSV template',sample.read_bytes(),'quotes.csv')
if not file:
    st.warning('Fictional practice quotes. Upload verified data before making pricing decisions.')
try:
    raw=pd.read_csv(file or sample)
    df=clean(raw)
except (KeyError,ValueError,UnicodeError):
    st.error('Use a UTF-8 CSV with the template headers.')
    st.stop()
st.caption(f'{len(raw)-len(df)} invalid rows excluded')
if df.empty:
    st.stop()
for key in ['currency','service','level']:
    selected=st.sidebar.selectbox(key.title(),sorted(df[key].unique()))
    df=df[df[key]==selected]
unit=df.currency.iloc[0]
a,b=st.columns(2)
quote=a.number_input('Your quote · '+unit,0.,value=250.)
hours=b.number_input('Total hours including revisions',.1,value=10.)
costs=a.number_input('Direct costs',0.,value=10.)
fee=b.number_input('Platform fee %',0.,99.,10.)
net,rank,band=compare(df.rate,quote,hours,costs,fee)
st.metric('Net hourly earnings before tax',f'{unit} {net:,.2f}',border=True)
if net<0:
    st.error('This quote does not cover costs.')
if len(df)<5:
    st.warning('Add at least five comparable quotes for a benchmark.')
    st.stop()
st.subheader(f'{rank:.0f}% of {len(df)} peers quoted less per hour')
st.write(f'For {hours:g} hours the middle 50% spans {unit} {band.iloc[0]:,.2f} to {band.iloc[2]:,.2f}.')
chart=pd.DataFrame({'Gross hourly rate':[band.iloc[0]/hours,band.iloc[1]/hours,band.iloc[2]/hours,quote/hours]},index=['P25','Median','P75','Yours'])
st.bar_chart(chart,sort=False)
st.download_button('Save comparison',chart.to_csv(),'comparison.csv')
