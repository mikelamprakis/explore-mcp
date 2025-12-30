import asyncio

from dotenv import load_dotenv
from agents import Agent, Runner, trace
from agents.mcp import MCPServerStdio
import os
from datetime import datetime

load_dotenv(override=True)

async def get_mcp_tools(params):
    async with MCPServerStdio(params=params, client_session_timeout_seconds=30) as server:
        mcp_tools = await server.list_tools()
    return mcp_tools

async def run_agent_with_mcp(instructions, request, params):
    model = "gpt-4.1-mini"
    async with MCPServerStdio(params=params, client_session_timeout_seconds=30) as mcp_server:
        agent = Agent(name="agent", instructions=instructions, model=model, mcp_servers=[mcp_server]) 
        with trace("conversation"):
            result = await Runner.run(agent, request)
        return result

async def type2_agent_with_mcp_server_calling_web_service_polygon_free():
    polygon_api_key = os.getenv("POLYGON_API_KEY")
    from polygon import RESTClient
    client = RESTClient(polygon_api_key)
    client.get_previous_close_agg("AAPL")[0]

    from labs.accounts_mcp_server.market import get_share_price
    price: float = get_share_price("AAPL")
    print(price)

    script_path = os.path.join(os.path.dirname(__file__), "accounts_mcp_server", "market_server.py")
    params = {"command": "uv", "args": ["run", "python", script_path]}
    market_server_mcp_tools = await get_mcp_tools(params)
    print(market_server_mcp_tools)

    instructions = "You answer questions about the stock market."
    request = "What's the share price of Apple?"
    print(f"Request : {request}\n--\n")
    response = await run_agent_with_mcp(instructions, request, params)
    print(f"Response : {response.final_output}\n\n")

async def type2_agent_with_mcp_server_calling_web_service_polygon_paid():
    load_dotenv(override=True)
    polygon_api_key = os.getenv("POLYGON_API_KEY")
    polygon_plan = os.getenv("POLYGON_PLAN")
    is_paid_polygon = polygon_plan == "paid"
    is_realtime_polygon = polygon_plan == "realtime"
    if is_paid_polygon:
        print("You've chosen to subscribe to the paid Polygon plan, so the code will look at prices on a 15 min delay")
    elif is_realtime_polygon:
        print(
            "Wowzer - you've chosen to subscribe to the realtime Polygon plan, so the code will look at realtime prices")
    else:
        print(
            "According to your .env file, you've chosen to subscribe to the free Polygon plan, so the code will look at EOD prices")


    params = {"command": "uvx",
              "args": ["--from", "git+https://github.com/polygon-io/mcp_polygon@v0.1.0", "mcp_polygon"],
              "env": {"POLYGON_API_KEY": polygon_api_key}
              }
    polygon_mcp_tools = await get_mcp_tools(params)
    print(polygon_mcp_tools)

    instructions = "You answer questions about the stock market."
    request = "What's the share price of Apple? Use your get_snapshot_ticker tool to get the latest price."
    print(f"Request : {request}\n--\n")
    result = await run_agent_with_mcp(instructions, request, params)
    print(f"Response : {result.final_output}\n\n")

async def type2_agent_with_mcp_server_calling_web_service_brave():
    env = {"BRAVE_API_KEY": os.getenv("BRAVE_API_KEY")}
    params = {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-brave-search"], "env": env}
    brave_mcp_tools = await get_mcp_tools(params)
    print(brave_mcp_tools)

    instructions = "You are able to search the web for information and briefly summarize the takeaways."
    request = f"Please research the latest news on Amazon stock price and briefly summarize its outlook.For context, the current date is {datetime.now().strftime('%Y-%m-%d')}"
    print(f"Request : {request}\n--\n")
    result = await run_agent_with_mcp(instructions, request, params)
    print(f"Response : {result.final_output}\n\n")


async def type1_agent_with_mcp_server_making_call_locally():
    # Use case with local database - runs locally, everything local
    params = {"command": "npx", "args": ["-y", "mcp-memory-libsql"], "env": {"LIBSQL_URL": "file:./memory/mike.db"}}
    await get_mcp_tools(params)
    instructions = """You have access to persistent memory tools that store and recall information across conversations. 
        CRITICAL INSTRUCTIONS:
        - When someone tells you information about themselves, you MUST use your memory/entity tools to STORE that information
        - When someone asks what you know about them, you MUST FIRST use your memory/entity tools to RECALL/SEARCH for information about them
        - The memory is persistent - information stored in one conversation is available in future conversations
        - Always check your memory tools before responding to questions about people you've talked to before
        - Look for tools with names like "create_entity", "update_entity", "get_entity", "search_entities", or similar memory-related functions"""

    # First request - store information (with a NEW agent)
    request1 = "My name's Mike. I'm an LLM engineer. I'm teaching a course about AI Agents, including the incredible MCP protocol. MCP is a protocol for connecting agents with tools, resources and prompt templates, and makes it easy to integrate AI agents with capabilities."
    print(f"Request 1: {request1}\n--\n")
    result1= await run_agent_with_mcp(instructions, request1, params)  # Create new agent
    print(f"Response 1: {result1.final_output}\n\n")

    # Second request - should recall information (with a DIFFERENT new agent)
    request2 = "My name's Mike. What do you know about me?"
    print(f"Request 2: {request2}\n--\n")
    result2 = await run_agent_with_mcp(instructions, request2, params)
    print(f"Response 2: {result2.final_output}\n--\n")

async def main():
    await type1_agent_with_mcp_server_making_call_locally()
    await type2_agent_with_mcp_server_calling_web_service_brave()
    await type2_agent_with_mcp_server_calling_web_service_polygon_free()
    await type2_agent_with_mcp_server_calling_web_service_polygon_paid()


if __name__ == "__main__":
    asyncio.run(main())
