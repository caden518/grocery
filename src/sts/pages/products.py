import streamlit as st


st.title("Products")

if 'cookies' in st.session_state and st.session_state['cookies'] is not None:
    st.write(st.session_state['cookies'])
else:
    st.write("No permission to access this page")
