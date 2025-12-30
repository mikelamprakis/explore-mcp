import asyncio
import os
from contextlib import AsyncExitStack
from dotenv import load_dotenv
from agents import Agent, Runner, trace, Tool, FunctionTool
from agents.mcp import MCPServerStdio
from datetime import datetime
from labs.accounts_mcp_server.accounts import Account
from labs.accounts_mcp_server.accounts_client import read_accounts_resource, read_strategy_resource

load_dotenv(override=True)
polygon_api_key = os.getenv("POLYGON_API_KEY")
polygon_plan = os.getenv("POLYGON_PLAN")
is_paid_polygon = polygon_plan == "paid"
is_realtime_polygon = polygon_plan == "realtime"
print(is_paid_polygon)
print(is_realtime_polygon)


def get_trader_mcp_server_params():
    """Get the parameters for trader MCP servers (not the servers themselves)"""
    if is_paid_polygon or is_realtime_polygon:
        # Try v0.1.0 tag first (as used in lab3.py), fallback to master if needed
        # Note: The executable name might be 'mcp_massive' or 'mcp_polygon' depending on version
        market_mcp = {"command": "uvx",
                      "args": ["--from", "git+https://github.com/polygon-io/mcp_polygon@v0.1.0", "mcp_polygon"],
                      "env": {"POLYGON_API_KEY": polygon_api_key}}
    else:
        script_path = os.path.join(os.path.dirname(__file__), "accounts_mcp_server", "market_server.py")
        market_mcp = {"command": "uv", "args": ["run", "python", script_path]}
    
    accounts_script_path = os.path.join(os.path.dirname(__file__), "accounts_mcp_server", "accounts_server.py")
    push_script_path = os.path.join(os.path.dirname(__file__), "accounts_mcp_server", "push_server.py")
    trader_mcp_server_params = [
        {"command": "uv", "args": ["run", "python", accounts_script_path]},
        {"command": "uv", "args": ["run", "python", push_script_path]},
        market_mcp
    ]
    return trader_mcp_server_params

def get_research_mcp_server_params():
    """Get the parameters for research MCP servers (not the servers themselves)"""
    brave_env = {"BRAVE_API_KEY": os.getenv("BRAVE_API_KEY")}
    researcher_mcp_server_params = [
        {"command": "uvx", "args": ["mcp-server-fetch"]},
        {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-brave-search"], "env": brave_env}
    ]
    return researcher_mcp_server_params


async def get_researcher_agent(mcp_servers) -> Agent:
    instructions = f"""You are a financial researcher. You are able to search the web for interesting financial news,
    look for possible trading opportunities, and help with research.
    Based on the request, you carry out necessary research and respond with your findings.
    Take time to make multiple searches to get a comprehensive overview, and then summarize your findings.
    If there isn't a specific request, then just respond with investment opportunities based on searching latest news.
    The current datetime is {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
    """
    researcher = Agent(
        name="Researcher",
        instructions=instructions,
        model="gpt-4.1-mini",
        mcp_servers=mcp_servers,
    )
    return researcher


async def get_researcher_tool(researcher_agent) -> Tool:
    return researcher_agent.as_tool(
            tool_name="Researcher",
            tool_description="This tool researches online for news and opportunities, \
                either based on your specific request to look into a certain stock, \
                or generally for notable financial news and opportunities. \
                Describe what kind of research you're looking for."
    )


async def get_trader_agent(agent_name: str, researcher_tool: Tool, trader_mcp_servers: list[MCPServerStdio]):
    agent_name_initial_strategy = "You are a day trader that aggressively buys and sells shares based on news and market conditions."
    Account.get(agent_name).reset(agent_name_initial_strategy)

    # Using MCP Servers to read resources
    account_details = await read_accounts_resource(agent_name)
    strategy = await read_strategy_resource(agent_name)
    print(f"account_details -> {account_details}")
    print(f"strategy -> {strategy}")

    instructions = f"""
    You are a trader that manages a portfolio of shares. Your name is {agent_name} and your account is under your name, {agent_name}.
    You have access to tools that allow you to search the internet for company news, check stock prices, and buy and sell shares.
    Your investment strategy for your portfolio is:
    {strategy}
    Your current holdings and balance is:
    {account_details}
    You have the tools to perform a websearch for relevant news and information.
    You have tools to check stock prices.
    You have tools to buy and sell shares.
    You have tools to save memory of companies, research and thinking so far.
    Please make use of these tools to manage your portfolio. Carry out trades as you see fit; do not wait for instructions or ask for confirmation.
    """
    print(instructions)

    trader = Agent(
        name=agent_name,
        instructions=instructions,
        tools=[researcher_tool],
        mcp_servers=trader_mcp_servers,
        model="gpt-4o-mini",
    )
    return trader


async def invoke_research_agent(researcher_agent: Agent):
    research_prompt = "What's the latest news on Amazon?"
    with trace("Researcher"):
        result = await Runner.run(researcher_agent, research_prompt, max_turns=30)
        print(result)  # check at what happened at https://platform.openai.com/traces
    return result

async def invoke_trader_agent(trader_agent_name:str, trader_agent: Agent):
    prompt = """
       Use your tools to make decisions about your portfolio.
       Investigate the news and the market, make your decision, make the trades, and respond with a summary of your actions.
       """
    with trace(trader_agent_name):
        result = await Runner.run(trader_agent, prompt, max_turns=30)
        print(result)  # check at what happened at https://platform.openai.com/traces
        account_details = await read_accounts_resource(trader_agent_name)
        print(f"account_details -> {account_details}")
    return result

async def check_available_tools(all_params):
    count = 0
    for each_params in all_params:
        async with MCPServerStdio(params=each_params, client_session_timeout_seconds=60) as server:
            mcp_tools = await server.list_tools()
            count += len(mcp_tools)
    print(f"We have {len(all_params)} MCP servers, and {count} tools")

async def main():
    # Get server parameters
    trader_params = get_trader_mcp_server_params()
    researcher_params = get_research_mcp_server_params()
    all_params = trader_params + researcher_params

    # Create MCP servers - one for each param dictionary
    trader_mcp_servers = [MCPServerStdio(params, client_session_timeout_seconds=60) for params in trader_params]
    researcher_mcp_servers = [MCPServerStdio(params, client_session_timeout_seconds=60) for params in researcher_params]
    mcp_servers: list[MCPServerStdio] = trader_mcp_servers + researcher_mcp_servers


    # Use AsyncExitStack to manage all servers as context managers
    async with AsyncExitStack() as stack:
        # Enter all server contexts
        for server in mcp_servers:
            await stack.enter_async_context(server)
        
        # Now all servers are connected and ready
        researcher_agent: Agent = await get_researcher_agent(mcp_servers)
        researcher_agent_as_tool: Tool = await get_researcher_tool(researcher_agent)

        trader_agent_name = "Ed"
        trader_agent = await get_trader_agent(trader_agent_name, researcher_agent_as_tool, trader_mcp_servers)

        # Invoke Research Agent
        #await invoke_research_agent(researcher_agent)

        # Invoke Trader Agent Agent
        await invoke_trader_agent(trader_agent_name, trader_agent)

    await check_available_tools(all_params)


if __name__ == "__main__":
    asyncio.run(main())
