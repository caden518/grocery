import streamlit as st
import base64
import os
from pathlib import Path
import pandas as pd



st.set_page_config(page_title="Ai robot", page_icon="💰", layout="wide", initial_sidebar_state="expanded")

st.title("Ai robot")

if st.button("Proceed to product"):
    st.session_state.cookies = "products"
    st.switch_page("pages/products.py")

content = st.text_input("Enter your content")

prompt = st.chat_input("Enter your prompt")
user_message = st.chat_message("human")
ai_message = st.chat_message("ai")
uplaod_file = st.file_uploader("Upload your files", type=["jpg", "jpeg", "png"])
print(f'--->{uplaod_file}')

if uplaod_file is not None:
    with user_message:
        st.image(uplaod_file)
        user_message.write(uplaod_file.name)
        bytes_data = uplaod_file.getvalue()
        base64_str = base64.b64encode(bytes_data).decode('utf-8')
        print(f'--->{base64_str}')


if prompt:
    user_message.write(prompt)
    ai_message.write("Thinking...")

st.divider()
st.sidebar.title("Ai robot")
st.sidebar.write("💰")  # 使用 write 或 markdown 来显示 emoji,st.image() 和 st.sidebar.image() 需要图像文件路径、URL 或图像数据对象，不能直接使用 emoji 字符串
st.sidebar.write("Ai robot1")
st.sidebar.write("Ai robot2")
st.button("Click me")
st.sidebar.button("Click me")
st.divider()
col1, col2, col3 = st.columns(spec=[1,1,2]) #spec = 3表示3列， 如果写成list，个数就是列数，值指定每列的宽度
col1.write("Hello")
col2.write("World")
col3.write("!")
with col3:
    st.button("Click me", key="button1") # name重名 必须用key来区分

#多元素容器
with st.container(border=True, height=100):
    st.write("multiple container")
    st.code('''
    with st.empty():
    st.write("single container")
    st.button("Click me", key="button2") #单元素容器里面后面会覆盖前面
    st.markdown("## Hello")
    st.caption("it's a caption")
    ''', language="python")
#单元素容器
with st.empty():
    st.write("single container")
    st.button("Click me", key="button2") #单元素容器里面后面会覆盖前面
    st.markdown("## Hello")
    st.caption("it's a caption")