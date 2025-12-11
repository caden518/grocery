from dotenv import load_dotenv
import os

load_dotenv(override=True)

OPEN_AI_KEY = os.getenv("OPEN_AI_KEY")
OPEN_AI_URL = os.getenv("OPEN_AI_URL")
OPEN_AI_VERSION = os.getenv("OPEN_AI_VERSION")
LANGSMITH_KEY=os.getenv("LANGSMITH_KEY")

ZHIPU_AI_KEY=os.getenv("ZHIPU_AI_KEY")

EMBEDDING_UL=os.getenv("EMBEDDING_UL")
EMBEDDING_MODEL=os.getenv("EMBEDDING_MODEL")

REDIS_HOST = os.getenv("REDIS_HOST")
REDIS_PORT = os.getenv("REDIS_PORT")
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD")
REDIS_USERNAME = os.getenv("REDIS_USERNAME")