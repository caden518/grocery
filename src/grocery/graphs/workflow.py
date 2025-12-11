from typing import TypedDict, Annotated
from langchain_core.messages import AnyMessage, HumanMessage, AIMessage
from operator import add
from langgraph.config import get_stream_writer
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver

class State(TypedDict):
    messages: Annotated[list[AnyMessage], add]
    type:str

nodes = ["supervisor", "travel", "joke", "qimainfo", "other", "resume"]

def get_message_content(msg):
    """统一获取消息内容，兼容字符串和消息对象"""
    if isinstance(msg, str):
        return msg
    elif hasattr(msg, 'content'):
        return msg.content
    else:
        return str(msg)

def other_node(state: State) -> State:
    print(f"---->entry other_node")
    writer = get_stream_writer()
    writer({"node": "----->other_node"})
    return {"messages":[HumanMessage(content="无法回答问题")], "type": "other"}

from openai import BadRequestError

def thinking_node(state: State) -> State:
    print(f"---->entry thinking_node")
    writer = get_stream_writer()
    writer({"node": "----->thinking_node"})
    system_prompt = """
    你是一个专业的企业经营管理助手，负责对用户的问题进行分类，并将任务分给其他Agent执行。
    如果用户的问题是和简历相关的，那就返回 resume 。
    如果用户的问题是和旅游路线规划相关的，那就返回 travel 。
    如果用户的问题是希望讲一个笑话，那就返回 joke 。
    如果用户的问题是和qima公司相关的，那就返回 qimainfo 。
    如果是其他的问题，返回 other 。
    除了这几个选项外，不要返回任何其他的内容。
    """
    current_type = state.get("type")
    
    # 如果 type 已存在且不是 None 也不是 END，说明子节点已经处理完，返回结果
    if current_type is not None and current_type != END:
        print(f"---->supervisor_step1: 已经获得问题处理类型: {current_type}")
        writer({"supervisor_step1": f'已经获得问题处理类型: {current_type}'})
        writer({"supervisor_step2": f'已经获得问题处理结果: {get_message_content(state["messages"][-1])}'})
        return {"type": END}
        
    # type 不存在或是 END，需要重新分类新消息
    # 获取最后一条用户消息（最新的输入）
    last_msg = state["messages"][-1]
    user_input = get_message_content(last_msg)
    print(f"---->supervisor_step2: 用户输入: {user_input}")
    
    prompts = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_input}
    ]
    try:
        ty = llm_openai.invoke(prompts).content
        if ty in nodes:
            writer({"supervisor_step": f'问题分类结果: {ty}'})
            print(f"---->supervisor_step: 问题分类结果: {ty}")
            return {"type": ty}
        else:
            raise ValueError(f"无法识别的类型: {ty}")
    except BadRequestError as ex:
        print(f"---->thinking_node BadRequestError: {ex.message}")
        return {"type": "END", "messages": [AIMessage(content=str(ex.message))]}
    except Exception as e:
        print(f"---->thinking_node error: {e}")
        return {"type": "END", "messages": [AIMessage(content=str(e.message))]}

    
from langchain_mcp_adapters.client import MultiServerMCPClient
import asyncio
from langgraph.prebuilt import create_react_agent
from grocery.llm.openai import llm_openai

async def travel_node(state: State) -> State:
    print(f"---->entry travel_node")
    writer = get_stream_writer()
    writer({"node": "----->travel_node"})
    prompts = [
        {"role": "system", "content": "你是一个专业的旅行路线规划师，请根据用户的问题生成一个旅行规划。字数控制在100字以内。"},
        {"role": "user", "content": get_message_content(state["messages"][-1])}
    ]
    tool_config = {
    "amap-maps": {
    "transport": "streamable_http",
    "url": "https://mcp.api-inference.modelscope.net/36318a9b083e4c/mcp",
    "headers": {
        "Authorization": "Bearer ms-32dbb5dd-dfdd-486a-b7f6-06775d954c2c"
    }
    }
    }
    print(f"---->travel_node get tools 1")
    mcp_client = MultiServerMCPClient(tool_config)
    print(f"---->travel_node get tools 2")
    tools = await mcp_client.get_tools()  # 异步获取工具 这块用同步就报错 需要进一步排查
    print(f"---->travel_node get tools {tools}")
    agent = create_react_agent(model=llm_openai, tools=tools) 
    result = await agent.ainvoke({"messages": prompts})
    print(f"---->travel_result: {result}")
    writer({"travel_result": f"----->{result}"})
    return {"messages": [HumanMessage(content=result["messages"][-1].content)], "type": "travel"}

def joke_node(state: State) -> State:
    print(f"---->entry joke_node")
    writer = get_stream_writer()
    writer({"node": "----->joke_node"})
    prompts = [
        {"role": "system", "content": "你是一个专业的笑话生成器，请根据用户的问题生成一个笑话。"},
        {"role": "user", "content": get_message_content(state["messages"][-1])}
    ]
    joke = llm_openai.invoke(prompts)
    writer({"joke_step": f'笑话生成结果: {joke}'})
    return {"messages":[HumanMessage(content=joke.content)], "type": "joke"}

from grocery.vector.arg import search_info, generate_answer
def qimainfo_node(state: State) -> State:
    print(f"---->entry qimainfo_node")
    writer = get_stream_writer()
    writer({"node": "----->qimainfo_node"})
    query : str = get_message_content(state["messages"][-1])
    examples = search_info(query)
    result = generate_answer(query, samples=examples)
    writer({"qimainfo_node_step": f'生成问题结果: {result}'})
    return {"messages":[HumanMessage(content=result)], "type": "qimainfo"}

from grocery.tools.fileutil import read_file_content_langchain, read_file_content
import os
async def resume_node(state: State) -> State:
    print(f"---->entry resume_node")
    writer = get_stream_writer()
    writer({"node": "----->resume_node"})
    user_input : str = get_message_content(state["messages"][-1])
    print(f"---->resume_node: 简历信息: {user_input}")
    resume_requirements = read_file_content(os.path.join(os.path.dirname(__file__), "..", "..", "..", "java_resume_evaluation.md"))
    print(f"---->resume_node: 简历要求: {resume_requirements}")
    if user_input is not None and "#" in user_input:
        query = user_input.split("#")[0]
        print(f"---->resume_node: 查询信息: {query}")
        file_full_path = user_input.split("#")[1]
        print(f"---->resume_node: 文件路径: {file_full_path}")
        file_content = read_file_content(file_full_path)
        print(f"---->resume_node: 简历内容: {file_content}")
        prompts = [
            {"role": "system", "content": 
            """你是一位资深的Java领域的技术面试官，拥有20年以上的Java开发和团队管理经验,
            请根据以下要求\n\n{resume_requirements}\n\n，对用户提交的简历进行评估：最终的评估结果请用markdown格式返回。
            返回的格式如下\n\n
            **综合评价
            **候选人姓名**:
            **得分**:
            **优势**:
            **不足**:
            **建议**:
            **是否推荐**:
            **备注**:
            """},
            {"role": "user", "content": file_content}
        ]
        agent = create_react_agent(model=llm_openai, tools=[]) 
        result = await agent.ainvoke({"messages": prompts})
        return {"messages": [HumanMessage(content=result["messages"][-1].content)], "type": "resume"}
    else:
        return {"messages":[HumanMessage(content="请上传简历文件")], "type": "resume"}

def route_func(state: State) -> str:
    ty = state["type"]
    if ty == "travel":
        return "travel_node"
    elif ty == "joke":
        return "joke_node"
    elif ty == "qimainfo":
        return "qimainfo_node"
    elif ty == "resume":
        return "resume_node"
    elif ty == END:
        return END
    else:
        return "other_node"

builder = StateGraph(State)
builder.add_node("thinking_node", thinking_node)
builder.add_node("resume_node", resume_node)
builder.add_node("travel_node", travel_node)
builder.add_node("joke_node", joke_node)
builder.add_node("qimainfo_node", qimainfo_node)
builder.add_node("other_node", other_node)

builder.add_edge(START, "thinking_node")
builder.add_conditional_edges("thinking_node", route_func, ["resume_node", "travel_node", "joke_node", "qimainfo_node", "other_node", END])
builder.add_edge("resume_node", "thinking_node")
builder.add_edge("travel_node", "thinking_node")
builder.add_edge("joke_node", "thinking_node")
builder.add_edge("qimainfo_node", "thinking_node")
builder.add_edge("other_node", "thinking_node")

checkpointer = InMemorySaver()
graph = builder.compile(checkpointer = checkpointer)