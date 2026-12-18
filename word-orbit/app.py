from art import render,counts,palettes
import streamlit as st
st.set_page_config(layout='wide')
st.title('Word Orbit')
a,b=st.columns([2,3])
with a:
    text=st.text_area('A journal entry or poem','rain wind river river wind cloud moon tide blue blue blue garden seed light night ocean wave leaf sky sky sky shore mist dew bird fern dawn dusk hill bloom',height=180,max_chars=50000)
    palette=st.radio('Ink',list(palettes),horizontal=True)
    edition=st.slider('Edition',0,100,0)
    st.caption('Each petal represents one of the 60 most frequent words. Larger petals mean more repetitions. Change edition to rearrange the print.')
    if not counts(text):
        st.warning('Add at least one word.')
        st.stop()
    image=render(text,palette,edition)
    st.download_button('Save vector print',image.encode(),'orbit.svg','image/svg+xml')
    with st.expander('Word counts'):
        st.dataframe([{'Word':w,'Count':n} for w,n in counts(text)])
b.image(image)
