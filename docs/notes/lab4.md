# Lab 4: Autonomous Traders - Building a Trading Agent

## Module Overview
Welcome to the Capstone project: **Autonomous Traders**!

This is an equity trading simulation featuring 4 Traders and a Researcher, all powered by multiple MCP servers providing tools and resources.

## Project Introduction

### Autonomous Traders System

An equity trading simulation with:
- **4 Traders** - Autonomous agents managing portfolios
- **1 Researcher** - Agent that performs market research
- **Multiple MCP Servers** providing tools and resources:
  1. Home-made Accounts MCP server (written by our engineering team!)
  2. Fetch (get webpage via a local headless browser)
  3. Memory
  4. Brave Search
  5. Financial data

The system also includes resources to read information about each trader's account and their investment strategy.

### Learning Goal
The goal of today's lab is to create a new Python module, `traders.py`, that will manage a single trader on our trading floor. We'll experiment and explore in the lab, then migrate to a Python module when we're ready.

## Getting Started

### Imports

```python
import os
from dotenv import load_dotenv
from agents import Agent, Runner, trace, Tool
from agents.mcp import MCPServerStdio
from IPython.display import Markdown, display
from datetime import datetime
from accounts_client import read_accounts_resource, read_strategy_resource
from accounts import Account

load_dotenv(override=True)
```

## Setting Up MCP Server Parameters

### Gathering MCP Params for Traders

First, let's set up the configuration for our trader's MCP servers:

```python
polygon_api_key = os.getenv("POLYGON_API_KEY")
polygon_plan = os.getenv("POLYGON_PLAN")

is_paid_polygon = polygon_plan == "paid"
is_realtime_polygon = polygon_plan == "realtime"

print(is_paid_polygon)
print(is_realtime_polygon)
```

### Configuring Market MCP Server

```python
if is_paid_polygon or is_realtime_polygon:
    market_mcp = {"command": "uvx", "args": ["--from", "git+https://github.com/polygon-io/mcp_polygon@master", "mcp_polygon"], "env": {"POLYGON_API_KEY": polygon_api_key}}
else:
    market_mcp = ({"command": "uv", "args": ["run", "market_server.py"]})

trader_mcp_server_params = [
    {"command": "uv", "args": ["run", "accounts_server.py"]},
    {"command": "uv", "args": ["run", "push_server.py"]},
    market_mcp
]
```

### Setting Up Researcher MCP Servers

```python
brave_env = {"BRAVE_API_KEY": os.getenv("BRAVE_API_KEY")}

researcher_mcp_server_params = [
    {"command": "uvx", "args": ["mcp-server-fetch"]},
    {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-brave-search"], "env": brave_env}
]
```

### Creating MCP Server Connections

```python
researcher_mcp_servers = [MCPServerStdio(params, client_session_timeout_seconds=30) for params in researcher_mcp_server_params]
trader_mcp_servers = [MCPServerStdio(params, client_session_timeout_seconds=30) for params in trader_mcp_server_params]
mcp_servers = trader_mcp_servers + researcher_mcp_servers
```

## Creating the Researcher Agent

### Researcher Agent Function

```python
async def get_researcher(mcp_servers) -> Agent:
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
```

### Converting Researcher to a Tool

Remember how this works for OpenAI Agents SDK, and the difference with handoffs:

```python
async def get_researcher_tool(mcp_servers) -> Tool:
    researcher = await get_researcher(mcp_servers)
    return researcher.as_tool(
            tool_name="Researcher",
            tool_description="This tool researches online for news and opportunities, \
                either based on your specific request to look into a certain stock, \
                or generally for notable financial news and opportunities. \
                Describe what kind of research you're looking for."
        )
```

### Testing the Researcher

```python
research_question = "What's the latest news on Amazon?"

for server in researcher_mcp_servers:
    await server.connect()
researcher = await get_researcher(researcher_mcp_servers)
with trace("Researcher"):
    result = await Runner.run(researcher, research_question, max_turns=30)
display(Markdown(result.final_output))
```

### Viewing Traces

- [OpenAI Platform Traces](https://platform.openai.com/traces)

## Setting Up a Trader Account

### Initializing Trader Strategy

```python
ed_initial_strategy = "You are a day trader that aggressively buys and sells shares based on news and market conditions."
Account.get("Ed").reset(ed_initial_strategy)

display(Markdown(await read_accounts_resource("Ed")))
display(Markdown(await read_strategy_resource("Ed")))
```

## Creating the Trader Agent

### Building Trader Instructions

```python
agent_name = "Ed"

# Using MCP Servers to read resources
account_details = await read_accounts_resource(agent_name)
strategy = await read_strategy_resource(agent_name)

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

prompt = """
Use your tools to make decisions about your portfolio.
Investigate the news and the market, make your decision, make the trades, and respond with a summary of your actions.
"""
```

### Viewing Instructions

```python
print(instructions)
```

## Running the Trader

### Executing the Trader Agent

```python
for server in mcp_servers:
    await server.connect()

researcher_tool = await get_researcher_tool(researcher_mcp_servers)
trader = Agent(
    name=agent_name,
    instructions=instructions,
    tools=[researcher_tool],
    mcp_servers=trader_mcp_servers,
    model="gpt-4o-mini",
)
with trace(agent_name):
    result = await Runner.run(trader, prompt, max_turns=30)
display(Markdown(result.final_output))
```

### Viewing Traces

- [OpenAI Platform Traces](http://platform.openai.com/traces)

### Checking Trading Results

```python
# And let's look at the results of the trading

await read_accounts_resource(agent_name)
```

## Reviewing the Python Module

### Module Structure

The code has been organized into several Python modules:

1. **`mcp_params.py`** - Where the MCP servers are specified. Includes familiar friends: memory and push notifications!

2. **`templates.py`** - Where the instructions and messages are set up (i.e., the System prompts and User prompts)

3. **`traders.py`** - Brings it all together

### Advanced Context Management

The code uses `AsyncExitStack` for tidy context management:

```python
async with AsyncExitStack() as stack:
    mcp_servers = [await stack.enter_async_context(MCPServerStdio(params)) for params in mcp_server_params]
```

This is a tidy way to combine multiple "with" statements (context managers) so you don't need nested context managers like:

```python
async with MCPServerStdio(params=params1) as mcp_server1:
    async with MCPServerStdio(params=params2) as mcp_server2:
        async with MCPServerStdio(params=params3) as mcp_server3:
            mcp_servers = [mcp_server1, mcp_server2, mcp_server3]
```

But it's equivalent.

## Using the Traders Module

### Importing and Using the Trader Class

```python
from traders import Trader
```

```python
trader = Trader("Ed")
```

```python
await trader.run()
```

```python
await read_accounts_resource("Ed")
```

### Viewing Traces

- [OpenAI Platform Traces](https://platform.openai.com/traces)

### Counting Total Tools

```python
from mcp_params import trader_mcp_server_params, researcher_mcp_server_params

all_params = trader_mcp_server_params + researcher_mcp_server_params("ed")

count = 0
for each_params in all_params:
    async with MCPServerStdio(params=each_params, client_session_timeout_seconds=60) as server:
        mcp_tools = await server.list_tools()
        count += len(mcp_tools)
print(f"We have {len(all_params)} MCP servers, and {count} tools")
```

## Summary

In this lab, you've learned:

1. **Building Complex Agent Systems:**
   - Creating specialized agents (Researcher, Trader)
   - Converting agents to tools for use by other agents
   - Managing multiple MCP servers simultaneously

2. **Resource Management:**
   - Reading account information from MCP resources
   - Reading strategy information from MCP resources
   - Using resources to configure agent behavior

3. **Advanced Patterns:**
   - Using `AsyncExitStack` for clean context management
   - Organizing code into reusable modules
   - Building autonomous agents that make decisions independently

4. **Trading Simulation:**
   - Creating agents that can research, analyze, and trade
   - Managing portfolios through MCP tools
   - Tracking agent performance and decisions

This lab demonstrates the power of combining multiple MCP servers to create sophisticated autonomous agent systems!

