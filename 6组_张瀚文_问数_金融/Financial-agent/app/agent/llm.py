from functools import lru_cache

from langchain.chat_models import init_chat_model

from app.conf.app_config import app_config


@lru_cache(maxsize=1)
def get_llm():
    if not app_config.llm.model_name or not app_config.llm.api_key:
        raise RuntimeError("请设置 FIN_LLM_MODEL 和 FIN_LLM_API_KEY")
    return init_chat_model(
        model=app_config.llm.model_name,
        api_key=app_config.llm.api_key,
        temperature=0,
    )

