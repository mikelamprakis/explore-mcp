import asyncio
import os
from agents import Agent, Runner, trace
from dotenv import load_dotenv
from agents.mcp import MCPServerStdio
from labs.accounts_mcp_server.accounts import Account

async def with_account_mcp_server(operation):
    script_path = os.path.join(os.path.dirname(__file__), "accounts_mcp_server", "accounts_server.py")
    params = {"command": "uv", "args": ["run", "python", script_path]}
    async with MCPServerStdio(params=params, client_session_timeout_seconds=30) as server:
        return await operation(server)

async def get_account_mcp_server_tools():
    script_path = os.path.join(os.path.dirname(__file__), "accounts_mcp_server", "accounts_server.py")
    params = {"command": "uv", "args": ["run", "python", script_path]}
    async with MCPServerStdio(params=params, client_session_timeout_seconds=30) as server:
        mcp_tools = await server.list_tools()
    return mcp_tools

def example_show_account_functions():
    account: Account = Account.get("Mike")
    print(f'account -> {account}')

    buy_status:str = account.buy_shares("AMZN", 3, "Because this bookstore website looks promising")
    print(f'buy_status -> {buy_status}')

    report:str = account.report()
    print(f'report -> {report}')

    list_of_transactions: list[dict] = account.list_transactions()
    print(f'list_of_transactions -> {list_of_transactions}')

async def example_using_tools_with_mcp_server():
    # Option 1: Get tools and use them after connection closes
    account_mcp_tools = await get_account_mcp_server_tools()
    [print(tool) for tool in account_mcp_tools]

    # Option 2: Use the callback pattern with with_account_mcp_server
    async def list_and_print_tools(server):
        """Callback function that receives the server and performs operations"""
        tools = await server.list_tools()
        print(f"Found {len(tools)} tools:")
        [print(f"  - {tool.name}: {tool.description}") for tool in tools]
        return tools

    async def get_balance_for_mike(server):
        """Example: Call a tool on the server"""
        tool_result = await server.call_tool("get_balance", {"name": "Mike"})
        return tool_result

    tools = await with_account_mcp_server(list_and_print_tools)
    [print(tool) for tool in tools]

    tool_result = await with_account_mcp_server(get_balance_for_mike)
    print(f'tool_result -> {tool_result.content[0].text}')

async def example_use_mcp_server_with_llm():
    async def call_llm(mcp_server):
        instructions = "You are able to manage an account for a client, and answer questions about the account."
        request = "My name is Mike and my account is under the name Mike. What's my balance and my holdings?"
        model = "gpt-4.1-mini"
        agent = Agent(name="account_manager", instructions=instructions, model=model, mcp_servers=[mcp_server])
        with trace("account_manager"):
            result = await Runner.run(agent, request)
        print(result.final_output)

    await with_account_mcp_server(call_llm)

async def example_with_mcp_client():
    from labs.accounts_mcp_server.accounts_client import get_accounts_tools_openai, read_accounts_resource, list_accounts_tools
    mcp_tools = await list_accounts_tools()
    print(mcp_tools)
    openai_tools = await get_accounts_tools_openai()
    print(openai_tools)

    request = "My name is Mike and my account is under the name Mike. What's my balance?"
    instructions = "You are able to manage an account for a client, and answer questions about the account."
    model = "gpt-4.1-mini"
    with trace("account_mcp_client"):
        agent = Agent(name="account_manager", instructions=instructions, model=model, tools=openai_tools)
        result = await Runner.run(agent, request)
        print(result.final_output)

    context = await read_accounts_resource("mike")
    print(context)

    report = Account.get("mike").report()
    print(report)


async def main():
    load_dotenv(override=True)
    example_show_account_functions()
    await example_using_tools_with_mcp_server()
    await example_use_mcp_server_with_llm()
    await example_with_mcp_client()


if __name__ == "__main__":
    asyncio.run(main())










