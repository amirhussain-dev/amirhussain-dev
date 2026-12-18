import streamlit as st
from planner import parse,Plan,run,compile_query
st.title('Query Compass')
st.caption('Retail sandbox · four fictional orders · one product per order · BDT')
q=st.text_input('Ask about orders','Top 3 regions by sales in 2026')
m,d,y,n=parse(q)
st.info('Confirm the interpretation. Only the fields shown below apply. Names, ranges and other filters in free text are ignored.')
def choice(label,values,guess):
    return st.selectbox(label,values,index=values.index(guess) if guess else None,key=q+label)
metric=choice('What should we measure?',['revenue','units','orders'],m)
group=choice('How should results be grouped?',['overall','region','product','month'],d)
year=st.text_input('Year · blank for all years',str(y or ''),key=q+'year')
limit=st.number_input('Top rows · 0 for all',0,100,n or 0,key=q+'limit')
if not metric or not group:
    st.warning('Choose a measure and grouping before SQL is generated.')
    st.stop()
if year and (not year.isdecimal() or len(year)!=4 or not 1000<=int(year)<=9998):
    st.error('Enter a four digit year between 1000 and 9998.')
    st.stop()
p=Plan(measure=metric,dimension=group,year=int(year) if year else None,limit=limit)
if st.button('Generate SQL and query sample',type='primary'):
    for pg in [False,True]:
        sql,params=compile_query(p,pg)
        st.subheader('PostgreSQL' if pg else 'SQLite')
        st.code(sql,language='sql')
        st.write('Bound parameters',params)
    st.dataframe(run(p))
