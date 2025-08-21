import app_config

from pandasai import config, load, chat, follow_up
from pandasai_custom.litellm_streaming import LiteLLM
from pandasai_custom.streaming_agent import StreamingAgent

# from pandasai import config as pai_config
# from pandasai_litellm import LiteLLM
# from pandasai import *
# import pandasai as _pai

# 2) re-export everything you want to keep
# from pandasai import *


llm = LiteLLM(model="o4-mini",
              stream=True,
              api_key=app_config.settings.OPENAI_KEY)

config.set({
    "llm": llm,
    "save_logs": True,
    "verbose": False,
    "enable_cache": False,
    "max_retries": 2,
    "temperature": 0,
    "seed": 26
})


def streaming_chat(query: str, *dataframes, sandbox=None, stream_handler=None):
    agent = StreamingAgent(list(dataframes), sandbox=sandbox)
    return agent.streaming_chat(query, stream_handler=stream_handler)


def draw_chart(chart_config, chart_path, *dataframes, sandbox=None):
    agent = StreamingAgent(list(dataframes), sandbox=sandbox)
    return agent.generate_chart(chart_config, chart_path)


__all__ = [
    # "Agent",
    # "DataFrame",
    # "VirtualDataFrame",
    "chat",
    "follow_up",
    "load"
    # Deprecated
    # "SmartDataframe",
    # "SmartDatalake",
]
