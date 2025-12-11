from langchain_openai import ChatOpenAI, AzureChatOpenAI, AzureOpenAIEmbeddings

from grocery.tools.envutils import OPEN_AI_KEY, LANGSMITH_KEY, OPEN_AI_URL, OPEN_AI_VERSION, EMBEDDING_UL, EMBEDDING_MODEL

llm_openai = AzureChatOpenAI(
        deployment_name="gpt-4o",
        azure_endpoint=OPEN_AI_URL,
        openai_api_key=OPEN_AI_KEY,
        openai_api_version=OPEN_AI_VERSION,
        model_name="gpt-4o",
        temperature=0.8 
)


embeddingModel = AzureOpenAIEmbeddings(
    deployment=EMBEDDING_MODEL,
    azure_endpoint=EMBEDDING_UL,
    api_key=OPEN_AI_KEY,
    api_version=OPEN_AI_VERSION,
    chunk_size=16
)