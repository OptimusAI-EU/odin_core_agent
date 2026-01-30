import os
import json
import yaml
from pathlib import Path

# Set METAGPT_PROJECT_ROOT before importing metagpt modules
# os.environ["METAGPT_PROJECT_ROOT"] = str(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


from google.adk.agents.llm_agent import Agent
from google.adk.models.lite_llm import LiteLlm
#!/usr/bin/env python
# -*- coding: utf-8 -*-
import asyncio
import logging
import agentops
import typer
from metagpt.const import CONFIG_ROOT
from metagpt.config2 import config

from metagpt.logs import logger
from metagpt.context import Context
from metagpt.roles.di.data_interpreter import DataInterpreter
from metagpt.utils.recovery_util import save_history

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = typer.Typer(add_completion=False, pretty_exceptions_show_locals=False)

async def execute_data_interpreter(requirement: str) -> str:
    """Execute data interpreter project with proper configuration"""
    # Set METAGPT_PROJECT_ROOT for this execution
    os.environ["METAGPT_PROJECT_ROOT"] = str(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    try:
        logger.info(f"Executing data interpreter with requirement: {requirement}")
        logger.info(f"Using LLM: {config.llm.model} via {config.llm.api_type}")
                    
        # Initialize data interpreter with context containing our config
        ctx = Context(config=config)
        di = DataInterpreter(context=ctx)
        rsp = await di.run(requirement)
        save_history(role=di)
        
        return rsp
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        logger.error(f"Data interpreter failed: {error_details}")
        return f"Error: {str(e)}\n{error_details}" 




DEFAULT_CONFIG = """# Full Example: https://github.com/geekan/MetaGPT/blob/main/config/config2.example.yaml
# Reflected Code: https://github.com/geekan/MetaGPT/blob/main/metagpt/config2.py
# Config Docs: https://docs.deepwisdom.ai/main/en/guide/get_started/configuration.html
llm:
  api_type: "openai"  # or azure / ollama / groq etc.
  model: "gpt-4-turbo"  # or gpt-3.5-turbo
  base_url: "https://api.openai.com/v1"  # or forward url / other llm url
  api_key: "YOUR_API_KEY"
"""


data_agent = Agent(
    model=LiteLlm(model="ollama_chat/qwen2.5-coder"),
    name='data_agent',
    description="A data interpreter agent that perfrms data analytics on given data.",
    instruction="""You are a helpful data interpreter assistant that performs data analysis when given a requirement.

When the user describes a data analysis requirement, use the 'execute_data_interpreter' tool to perform data analysis.

You can customize the project with these options:
- requirement: The main data analysis requirement (required)

Ask the user for clarification if needed, or use sensible defaults.""",
   
   
    tools=[execute_data_interpreter]
)













    