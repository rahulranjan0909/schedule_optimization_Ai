import os

from dotenv import load_dotenv


load_dotenv()

AI_PROVIDER = os.getenv("AI_PROVIDER", "open_source")

OPEN_SOURCE_API_BASE = os.getenv("OPEN_SOURCE_API_BASE", "http://localhost:11434/v1")
OPEN_SOURCE_API_KEY = os.getenv("OPEN_SOURCE_API_KEY", "ollama")
OPEN_SOURCE_MODEL = os.getenv("OPEN_SOURCE_MODEL", "llama3:latest")

AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT")
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-10-21")
