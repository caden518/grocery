import logging
import os
from langchain_redis import RedisVectorStore, RedisConfig
from grocery.llm.openai import embeddingModel, llm_openai
from langchain_core.prompts import ChatPromptTemplate
from openai import BadRequestError
from grocery.tools.envutils import REDIS_HOST, REDIS_PORT, REDIS_PASSWORD,REDIS_USERNAME

logging.getLogger("httpx").setLevel(logging.ERROR)
logging.getLogger("redisvl").setLevel(logging.ERROR)


if REDIS_PASSWORD is not None and REDIS_PASSWORD != "":
    redis_url = f"redis://{REDIS_USERNAME}:{REDIS_PASSWORD}@{REDIS_HOST}:{REDIS_PORT}"
else:
    redis_url = f"redis://{REDIS_HOST}:{REDIS_PORT}"

redis_config = RedisConfig(
    redis_url=redis_url,
    index_name="qima_info",
)

vector_store = RedisVectorStore(
    embeddingModel,
    config=redis_config,
)


def load_info_to_redis(csv_path: str):
    lines = []
    with open(csv_path, "r", encoding="utf-8") as f:
        for line in f:
            lines.append(line.strip())
    
    print(f"Loaded {len(lines)} lines from CSV")
    print("Adding texts to vector store...")
    vector_store.add_texts(lines)
    print("Successfully added texts to Redis vector store!")

def search_info(query: str) -> list[str]:
    samples = []
    results = vector_store.similarity_search_with_score(query, k=10)
    for doc, score in results:
        samples.append(doc.page_content)

    return samples

def generate_answer(query: str, samples: list[str]) -> str:
    prompt_template = ChatPromptTemplate.from_messages([
        ("system","""
        你是一个来自qima公司的资深客服请回答用户提出的关于qima公司的问题，可以参考下面的信息。
        参考信息：
        {samples}
        请用英文回答问题，不要使用中文。
        """),
        ("user","{text}")
    ])
    try:
        prompts = prompt_template.invoke({"samples": samples, "text": query})
        res = llm_openai.invoke(prompts)
        return res.content
    except BadRequestError as ex:
        print(f"---->generate_answer BadRequestError: {ex}")
        return f"answer question failed: {ex.message}"
    except Exception as e:
        print(f"---->generate_answer error: {e}")
        return "I can't answer your question"






if __name__ == "__main__":
    # load_info_to_redis("E:\example\grocery\qima_company_info.txt")
    
    samples = search_info("qima values")
    result = generate_answer("qima values", samples)
    print(result)

