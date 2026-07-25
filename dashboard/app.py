import streamlit as st
from hybrid_rag.core import RAGEngine
st.set_page_config(page_title='Hybrid RAG',layout='wide'); st.title('Hybrid RAG Internal Docs')
e=RAGEngine(); q=st.text_input('Question')
mode=st.radio('Retrieval',['hybrid','dense'],horizontal=True)
if q:
 r=e.ask(q,mode); st.metric('Confidence',r['confidence']); st.write(r['answer']); st.subheader('Retrieved evidence'); st.dataframe(r['retrieved'])
