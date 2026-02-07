import os
import json
import logging
import asyncio
import subprocess
import time
import socket
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

from browser_use import Agent as BrowserAgent, Browser, ChatOpenAI, ChatOllama, ChatGroq, ChatAnthropic
from google.adk.agents.llm_agent import Agent
from google.adk.models.lite_llm import LiteLlm

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def is_port_open(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(1)
        return s.connect_ex(('127.0.0.1', port)) == 0

def setup_browser():
    port = 9222
    if is_port_open(port):
        logger.info(f"Port {port} is already open. Assuming Chrome is ready.")
        return

    logger.info("Chrome debug port not detected. Starting setup...")
    
    # Kill any existing Chrome processes to free up the profile
    subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe', '/T'], capture_output=True, text=True)
    time.sleep(2)

    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    agent_data_dir = os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Agent Data")
    
    if not os.path.exists(agent_data_dir):
        os.makedirs(agent_data_dir)
        logger.info(f"Created agent data directory: {agent_data_dir}")
        
    # Clone identity if Default profile doesn't exist
    main_default = os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\User Data\Default")
    agent_default = os.path.join(agent_data_dir, "Default")
    
    if not os.path.exists(agent_default):
        logger.info("Cloning main profile identity (Cookies/History)...")
        # robocopy is built-in on Windows and efficient for this
        subprocess.run(['robocopy', main_default, agent_default, '/E', '/XJ', '/R:0', '/W:0', '/NFL', '/NDL', '/NJH', '/NJS'], capture_output=True)

    logger.info("Launching Chrome with debug port 9222...")
    subprocess.Popen([chrome_path, f'--remote-debugging-port={port}', f'--user-data-dir={agent_data_dir}'])
    
    # Wait for the port to become active
    for i in range(15):
        time.sleep(1)
        if is_port_open(port):
            logger.info("Chrome launched successfully.")
            return
            
    raise RuntimeError("Failed to launch Chrome or open debug port 9222.")

# Global browser instance
_browser = None

def get_browser():
    global _browser
    if _browser is None:
        setup_browser()
        _browser = Browser(cdp_url="http://127.0.0.1:9222")
    return _browser

# The browser will now be initialized lazily via get_browser()


api_key = os.getenv('OPENROUTER_API_KEY')
base_url = 'https://openrouter.ai/api/v1'
# llm = ChatOpenAI(model='nvidia/nemotron-nano-12b-v2-vl:free', api_key=api_key, base_url=base_url)
# llm = ChatOpenAI(model='qwen/qwen3-coder:free', api_key=api_key, base_url=base_url)
# llm = ChatOllama(model='qwen2.5vl:3b')  
llm = ChatOllama(model='qwen2.5-coder')
# llm = ChatOpenAI(model='arcee-ai/trinity-large-preview:free', api_key=api_key, base_url=base_url)  

async def execute_browseruse(task):
    agent = BrowserAgent(
        task=task,
        browser=get_browser(),
        llm=llm,
        vision=False    
    )
    await agent.run()



browser_agent = Agent(
    model=LiteLlm(model="ollama_chat/qwen2.5-coder"),
    name='browser_agent',
    description="A browser use agent that can perform tasks on the web.",
    instruction="""You are a helpful browser use assistant that helps users browse the web.
When the user provides a task, use the 'execute_browseruse' tool to perform it.
If the specific task is not clear, ask for clarification.
""",
    tools=[execute_browseruse]
)


# if __name__ == "__main__":
    # EMAIL_ADDRESS = os.getenv('EMAIL_ADDRESS')
    # PASSWORD = os.getenv('PASSWORD')
    # asyncio.run(execute_browseruse(task="""
    #         1. Go to https://www.upwork.com/nx/find-work/most-recent 
    #         2. if needed, log in with the credentials Email:  {EMAIL_ADDRESS}, use click action to click on continue button, on next screen fill in Password: {PASSWORD} and use click action to click log in button.
    #         3. Use click action to click on the title of jobs to open project details.
    #         4. Use extract action to scrape the contents of the job detais page.
    #         5. Save results to jobs.csv using write_file action.
    #         6. Use click action on back button to go back to the main (previous) page.
    #         7. Repeat steps 3-6 for the next 10 jobs.
    #         8. Close the browser.
    #         """))