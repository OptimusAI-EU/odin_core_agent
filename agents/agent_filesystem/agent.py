# ./adk_agent_samples/mcp_agent/agent.py
import os # Required for path operations
from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

# Use the parent directory (adk workspace) as the accessible folder
# The MCP server will be able to access all files in this directory
TARGET_FOLDER_PATH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

filesystem_agent = LlmAgent(
    model=LiteLlm(model="ollama_chat/qwen3:8b"),
    name='filesystem_agent',
    instruction='Help the user manage their files. You can list files, read files, etc.',
    tools=[
        McpToolset(
            connection_params=StdioConnectionParams(
                server_params = StdioServerParameters(
                    command='npx',
                    args=[
                        "-y",  # Argument for npx to auto-confirm install
                        "@modelcontextprotocol/server-filesystem",
                        # IMPORTANT: This MUST be an ABSOLUTE path to a folder the
                        # npx process can access.
                        # Replace with a valid absolute path on your system.
                        # For example: "/Users/youruser/accessible_mcp_files"
                        # or use a dynamically constructed absolute path:
                        os.path.abspath(TARGET_FOLDER_PATH),
                    ],
                ),
                # Increase timeout significantly to handle slow LLM responses on CPU
                # This timeout applies to all MCP operations including tool calls
                timeout=3600.0,  # 60 minutes - adjust based on your LLM speed
            ),
            # Optional: Filter which tools from the MCP server are exposed
            # tool_filter=['list_directory', 'read_file']
        )
    ],
)