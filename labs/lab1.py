import asyncio

from dotenv import load_dotenv
from agents import Agent, Runner, trace
from agents.mcp import MCPServerStdio
import os
from mcp import Tool

async def get_mcp_tools(params: dict) -> list[Tool]:
    async with MCPServerStdio(params=params, client_session_timeout_seconds=60) as server:
        mcp_tools = await server.list_tools()
    return mcp_tools

async def agent_with_mcp(files_params: dict, playwright_params: dict):
    instructions = """
    You browse the internet to accomplish your instructions.
    You are highly capable at browsing the internet independently to accomplish your task, 
    including accepting all cookies and clicking 'not now' as
    appropriate to get to the content you need. If one website isn't fruitful, try another. 
    Be persistent until you have solved your assignment,
    trying different options and sites as needed.
    """
    async with MCPServerStdio(params=files_params, client_session_timeout_seconds=60) as mcp_server_files:
        async with MCPServerStdio(params=playwright_params, client_session_timeout_seconds=60) as mcp_server_browser:
            agent = Agent(
                name="investigator",
                instructions=instructions,
                model="gpt-4.1-mini",
                mcp_servers=[mcp_server_files, mcp_server_browser]
                )
            with trace("investigate"):
                result = await Runner.run(agent, "Find a great recipe for Banoffee Pie, then summarize it in markdown to banoffee.md")
                print(result.final_output)

async def main():
    load_dotenv(override=True)

    fetch_params = {"command": "uvx", "args": ["mcp-server-fetch"]}
    fetch_tool = await get_mcp_tools(fetch_params)
    print(f"fetch_tool -> {fetch_tool}")

    playwright_params = {"command": "npx", "args": ["@playwright/mcp@latest"]}
    playwright_tools = await get_mcp_tools(playwright_params)
    print(f"playwright_tools -> {playwright_tools}")

    sandbox_path = os.path.abspath(os.path.join(os.getcwd(), "sandbox"))
    files_params = {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem", sandbox_path]}
    file_tools = await get_mcp_tools(files_params)
    print(f"file_tools -> {file_tools}")

    await agent_with_mcp(files_params, playwright_params)

if __name__ == "__main__":
    asyncio.run(main())



