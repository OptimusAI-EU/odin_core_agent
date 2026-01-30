import asyncio
import logging
import sys
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).parent.absolute()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

# Also add odin_orchestrator to path
sys.path.append(str(PROJECT_ROOT / "odin_orchestrator"))

from google.adk.runners import Runner
from google.adk.sessions.in_memory_session_service import InMemorySessionService
from google.genai import types
from google.adk.agents import RunConfig

# Import the orchestrator's root agent
from odin_orchestrator.agent import root_agent

async def main():
    # Only show INFO logs for google_adk to avoid too much noise
    logging.basicConfig(level=logging.INFO)
    logging.getLogger("google_adk").setLevel(logging.INFO)
    
    app_name = "OdinVerification"
    session_service = InMemorySessionService()
    runner = Runner(
        app_name=app_name,
        agent=root_agent,
        session_service=session_service
    )
    
    user_id = "test_user"
    session_id = "test_session"
    await session_service.create_session(app_name=app_name, user_id=user_id, session_id=session_id)
    
    # Task for the orchestrator
    task = "Please perform a deep research on 'Recent advancements in AI Agentic Workflows' and save the report."
    print(f"\n[USER]: {task}\n")
    
    new_message = types.Content(role="user", parts=[types.Part.from_text(text=task)])
    
    print("[AGENT]: ", end="", flush=True)
    try:
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=new_message,
            run_config=RunConfig()
        ):
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        print(part.text, end="", flush=True)
            elif event.actions and event.actions.transfer_to_agent:
                print(f"\n[SYSTEM]: Transferring to {event.actions.transfer_to_agent}...\n")
    except Exception as e:
        print(f"\n[ERROR]: {str(e)}")
        import traceback
        traceback.print_exc()
    print("\n")

if __name__ == "__main__":
    asyncio.run(main())
