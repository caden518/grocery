import streamlit as st
import streamlit.components.v1 as components
from grocery.graphs.workflow import graph
from langchain_core.messages import HumanMessage
import asyncio
from pathlib import Path

_current_dir = Path(__file__).parent
_app_root = _current_dir.parent
AI_AVATAR = str(_app_root / "images" / "favicon.ico")
HUMAN_AVATAR =str(_app_root / "images" / "personal.jpg")

st.set_page_config(page_title="Ai robot", page_icon=AI_AVATAR, layout="wide", initial_sidebar_state="expanded")

userName = "caden"
config = {"configurable": {"thread_id": userName}}
key = f"config_{userName}"

if "messages" not in st.session_state:
    st.session_state.messages = []

if key not in st.session_state:
    st.session_state[key] = config

# 文件上传状态
if "upload_file" not in st.session_state:
    st.session_state.upload_file = None


# 创建消息容器，确保所有消息显示在文件上传组件之前
messages_container = st.container()

# 在消息容器中显示所有历史消息
with messages_container:
    for message in st.session_state.messages:
        # 确保 role 是有效的 Streamlit chat_message 角色（human 或 ai）
        # 如果 message 中有 type 字段，忽略它，只使用 role
        role = message.get("role", "ai")

        if role in ["travel", "joke", "qimainfo", "other", "resume", "supervisor"]:
            role = "ai"
            # 同时修正 session_state 中的错误数据
            message["role"] = "ai"
        elif role not in ["human", "ai", "assistant"]:
            role = "ai"
            message["role"] = "ai"
        
        # 根据角色选择对应的头像
        avatar = HUMAN_AVATAR if role == "human" else AI_AVATAR
        with st.chat_message(role, avatar=avatar):
            st.markdown(message["content"])

# Chat输入框（必须在处理输入之前定义）
prompt = st.chat_input(placeholder="Enter a message")

# 处理用户输入
if prompt is not None:
    # 先添加human消息到session_state
    st.session_state.messages.append({"role": "human", "content": prompt})
    
    # 在消息容器中显示human消息（因为它在循环之后才添加到session_state）
    with messages_container:
        with st.chat_message("human", avatar=HUMAN_AVATAR):
            st.markdown(prompt)
    
    # 使用 astream() 方法获取流式响应，指定 stream_mode="messages" 实现逐 token 流式输出
    # LangGraph 的 astream() 需要传入状态字典，而不是消息列表
    if st.session_state.upload_file is not None:
        prompt = prompt + "#" + str(st.session_state.upload_file)
    state = {"messages": [HumanMessage(content=prompt)]}
    async_stream = graph.astream(state, stream_mode="messages", config=st.session_state[key])
    # 使用列表来收集响应内容
    response_parts = []
    
    def generate_response():
        # 创建一个新的事件循环来运行异步生成器
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            # 使用队列来在异步和同步之间传递数据
            queue = asyncio.Queue()
            
            async def process_stream():
                try:
                    # 需要过滤掉的中间节点（分类节点）
                    filtered_nodes = ["thinking_node"]
                    # 最终节点（用户应该看到的消息）
                    final_nodes = ["other_node", "travel_node", "joke_node", "qimainfo_node", "resume_node"]
                    
                    async for chunk in async_stream:
                        # stream_mode="messages" 返回格式为 (token, metadata) 的 2 元组
                        if isinstance(chunk, tuple) and len(chunk) == 2:
                            token, metadata = chunk
                            
                            # 从 metadata 中获取节点名称
                            node_name = metadata.get('langgraph_node', '')
                            
                            # 过滤掉 thinking_node 的消息（分类结果不应该显示给用户）
                            if node_name in filtered_nodes:
                                continue
                            
                            # 只处理最终节点的消息
                            if node_name not in final_nodes:
                                # 如果节点名不在最终节点列表中，也跳过（避免显示其他中间消息）
                                continue
                            
                            # token 可能是字符串或消息对象
                            if isinstance(token, str):
                                content = token
                            elif hasattr(token, 'content'):
                                content = token.content
                            else:
                                content = str(token)
                            
                            # 过滤掉空内容
                            if isinstance(content, str) and content.strip():
                                await queue.put(content)
                        # 兼容其他格式（如 values 模式）
                        elif hasattr(chunk, 'content'):
                            content = chunk.content
                            if isinstance(content, str) and content.strip():
                                await queue.put(content)
                        elif isinstance(chunk, dict):
                            # 如果是字典，尝试从 messages 中提取最后一条消息
                            if 'messages' in chunk and chunk['messages']:
                                last_msg = chunk['messages'][-1]
                                content = last_msg.content if hasattr(last_msg, 'content') else str(last_msg)
                                if isinstance(content, str) and content.strip():
                                    await queue.put(content)
                        elif isinstance(chunk, str):
                            if chunk.strip():
                                await queue.put(chunk)
                except Exception as e:
                    print(f"Error in process_stream: {e}")
                finally:
                    await queue.put(None)  # 结束标记
            
            # 启动异步任务
            task = loop.create_task(process_stream())
            
            # 同步生成器从队列中获取数据
            while True:
                try:
                    item = loop.run_until_complete(queue.get())
                    if item is None:  # 结束标记
                        break
                    response_parts.append(item)
                    yield item
                except Exception as e:
                    print(f"Error in generate_response: {e}")
                    break
            
            # 等待任务完成
            try:
                loop.run_until_complete(task)
            except Exception as e:
                print(f"Error waiting for task: {e}")
        finally:
            loop.close()
    
    # 流式输出（在消息容器中），使用 spinner 包裹
    with messages_container:
        with st.chat_message("ai", avatar=AI_AVATAR):
            # 使用 st.write_stream() 显示流式内容，spinner 会在流式输出完成后自动关闭
            with st.spinner("Thinking..."):
                st.write_stream(generate_response())
    
    # 保存完整的响应到 session_state（在 spinner 外部）
    full_response = "".join(response_parts)
    if full_response.strip():  # 只有当有响应内容时才保存
        st.session_state.messages.append({"role": "ai", "content": full_response})
    else:
        # 如果没有响应内容，添加一个默认消息
        default_message = "抱歉，我无法处理这个问题。"
        st.session_state.messages.append({"role": "ai", "content": default_message})
    
    # rerun 在 spinner 外部调用，确保 spinner 已经关闭
    st.rerun()

# 文件上传大小限制（5MB）
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

# 文件上传器
upload_file = st.file_uploader(
    label="Upload",
    type=["txt", "doc", "docx", "pdf"],
    help=f"TXT, DOC, DOCX, PDF (max 5MB)",
    label_visibility="collapsed"
)

# 检查文件大小
if upload_file is not None:
    print(f"---->upload_file: {upload_file.name}")
    file_size = len(upload_file.getvalue())
    if file_size > MAX_FILE_SIZE:
        st.error(f"❌ 文件过大！")
        upload_file = None
    else:
        files_dir = _app_root.parent.parent / "files"
        files_dir.mkdir(parents=True, exist_ok=True)
        file_path = files_dir / upload_file.name
        with open(file_path, "wb") as f:
            f.write(upload_file.getvalue())
        st.toast(f"✅ 文件已上传: {upload_file.name}", duration=1)
        st.session_state.upload_file = str(file_path)