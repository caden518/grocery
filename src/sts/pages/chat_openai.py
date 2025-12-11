import streamlit as st
from grocery.llm.openai import llm_openai
from langchain_core.messages import HumanMessage
st.title("Chats")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Enter a message"):
    st.session_state.messages.append({"role": "human", "content": prompt})
    with st.chat_message("human"):
        st.markdown(prompt)
    with st.spinner("Thinking..."):
        # 流式输出
        with st.chat_message("ai"):
            # 使用 stream() 方法获取流式响应，需要传入消息对象列表
            messages = [HumanMessage(content=prompt)]
            stream = llm_openai.stream(messages)
            # 使用列表来收集响应内容
            response_parts = []
            
            # 创建一个生成器函数来提取每个 chunk 的内容
            def generate_response():
                for chunk in stream:
                    # LangChain 的 stream() 返回 AIMessageChunk 对象
                    if hasattr(chunk, 'content'):
                        content = chunk.content
                    elif isinstance(chunk, str):
                        content = chunk
                    else:
                        # 如果是其他类型，尝试转换为字符串
                        content = str(chunk) if chunk else ""
                    
                    if content:  # 只处理非空内容
                        response_parts.append(content)
                        yield content
            
            # 使用 st.write_stream() 显示流式内容
            st.write_stream(generate_response())
        
        # 保存完整的响应到 session_state
        full_response = "".join(response_parts)
        st.session_state.messages.append({"role": "ai", "content": full_response})


