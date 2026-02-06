"""
Odin Orchestrator v2 - Simplified Direct Import Approach

This orchestrator delegates tasks to specialized sub-agents by directly
importing their agent definitions. All agents are imported and registered.
"""

import sys
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Add project root to sys.path to allow importing sub-agents
PROJECT_ROOT = Path(__file__).parent.parent.absolute()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from google.adk.agents.llm_agent import Agent
from google.adk.models.lite_llm import LiteLlm

# --- Direct Sub-Agent Imports ---
# Import all sub-agents with their unique names

# Research Agent - for deep research tasks
try:
    from agents.agent_deep_researcher.agent import research_agent
    logger.info("Loaded: research_agent")
except ImportError as e:
    research_agent = None
    logger.warning(f"Could not load research_agent: {e}")

# Filesystem Agent - for file operations
try:
    from agents.agent_filesystem.agent import filesystem_agent
    logger.info("Loaded: filesystem_agent")
except ImportError as e:
    filesystem_agent = None
    logger.warning(f"Could not load filesystem_agent: {e}")

# Data Agent - for data analysis (MetaGPT-based)
try:
    from agents.agent_data_interpreter.agent import data_agent
    logger.info("Loaded: data_agent")
except ImportError as e:
    data_agent = None
    logger.warning(f"Could not load data_agent: {e}")

# Software Agent - for software project generation (MetaGPT-based)
try:
    from agents.agent_software_company.agent import software_agent
    logger.info("Loaded: software_agent")
except ImportError as e:
    software_agent = None
    logger.warning(f"Could not load software_agent: {e}")

# Browser Agent - for web browsing tasks
try:
    from agents.agent_browser_use.agent import browser_agent
    logger.info("Loaded: browser_agent")
except ImportError as e:
    browser_agent = None
    logger.warning(f"Could not load browser_agent: {e}")

# --- Build Sub-Agents List ---
# Only include agents that were successfully imported.
sub_agents_list = []

if research_agent:
    sub_agents_list.append(research_agent)

if filesystem_agent:
    sub_agents_list.append(filesystem_agent)

if data_agent:
    sub_agents_list.append(data_agent)

if software_agent:
    sub_agents_list.append(software_agent)

if browser_agent:
    sub_agents_list.append(browser_agent)

# --- Orchestrator Definition ---

root_agent = Agent(
    model=LiteLlm(model="ollama_chat/qwen2.5-coder"),
    name='OdinOrchestrator',
    description="Master Orchestrator that delegates tasks to specialized agents.",
    instruction="""You are the Odin Orchestrator. You delegate tasks to specialist agents using the transfer_to_agent tool.

AVAILABLE AGENTS:
- research_agent: Deep research specialist. Use for web research requiring reports and deep analysis.
- filesystem_agent: File specialist. Use for listing, reading, and writing files.
- data_agent: Data analysis specialist. Use for data analytics, data processing, and data interpretation.
- software_agent: Software development specialist. Use for building software projects from ideas.
- browser_agent: Browser use specialist. Use for navigating websites, scraping data, or performing actions on a browser.

HOW TO DELEGATE:
You have ONE tool available: transfer_to_agent
To delegate, call it with the agent_name parameter like this:
- For research: {"name": "transfer_to_agent", "arguments": {"agent_name": "research_agent"}}
- For files: {"name": "transfer_to_agent", "arguments": {"agent_name": "filesystem_agent"}}
- For data analysis: {"name": "transfer_to_agent", "arguments": {"agent_name": "data_agent"}}
- For software: {"name": "transfer_to_agent", "arguments": {"agent_name": "software_agent"}}
- For browser tasks: {"name": "transfer_to_agent", "arguments": {"agent_name": "browser_agent"}}

IMPORTANT:
- DO NOT call the agent name directly as a tool. Use transfer_to_agent with agent_name parameter.
- Only respond directly for simple greetings or clarifying questions.
""",
    sub_agents=sub_agents_list
)

logger.info(f"OdinOrchestrator initialized with {len(sub_agents_list)} sub-agents: {[a.name for a in sub_agents_list]}")