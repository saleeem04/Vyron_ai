import os

from dotenv import load_dotenv

load_dotenv()


OPENAI_API_KEY = os.getenv(
    "OPENAI_API_KEY"
)


VYRON_PROVIDER = os.getenv(
    "VYRON_PROVIDER",
    "ollama"
)


VYRON_MODEL = os.getenv(
    "VYRON_MODEL",
    "qwen3:0.6b"
)


VYRON_MAX_TOOL_CALLS = int(
    os.getenv(
        "VYRON_MAX_TOOL_CALLS",
        "3"
    )
)