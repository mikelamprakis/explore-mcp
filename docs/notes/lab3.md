# Lab 3: Exploring Different Types of MCP Servers

## Module Overview

This lab explores different types of MCP servers and demonstrates how to integrate them into your agents. We'll cover three main categories:

1. **Local MCP Servers** - Everything runs locally
2. **Local MCP Servers with Web Service Calls** - Runs locally but calls external APIs
3. **Remote MCP Servers** - Hosted/managed servers (less common)

## Getting Started

### Imports

```python
from dotenv import load_dotenv
from agents import Agent, Runner, trace
from agents.mcp import MCPServerStdio
import os
from IPython.display import Markdown, display
from datetime import datetime
load_dotenv(override=True)
```

## Type 1: Local MCP Servers

### Memory MCP Server - Knowledge Graph Based Memory

The first example is a knowledge-graph based memory system. It's a persistent memory store of entities, observations about them, and relationships between them.

**Resource:**
- [Memory MCP Server on GitHub](https://github.com/modelcontextprotocol/servers/tree/main/src/memory)

### Setting Up the Memory Server

```python
params = {"command": "npx", "args": ["-y", "mcp-memory-libsql"], "env": {"LIBSQL_URL": "file:./memory/ed.db"}}

async with MCPServerStdio(params=params, client_session_timeout_seconds=30) as server:
    mcp_tools = await server.list_tools()

mcp_tools
```

### Using Memory for Persistent Storage

```python
instructions = "You use your entity tools as a persistent memory to store and recall information about your conversations."
request = "My name's Ed. I'm an LLM engineer. I'm teaching a course about AI Agents, including the incredible MCP protocol. \
MCP is a protocol for connecting agents with tools, resources and prompt templates, and makes it easy to integrate AI agents with capabilities."
model = "gpt-4.1-mini"
```

```python
async with MCPServerStdio(params=params, client_session_timeout_seconds=30) as mcp_server:
    agent = Agent(name="agent", instructions=instructions, model=model, mcp_servers=[mcp_server])
    with trace("conversation"):
        result = await Runner.run(agent, request)
    display(Markdown(result.final_output))
```

### Recalling Stored Information

```python
async with MCPServerStdio(params=params, client_session_timeout_seconds=30) as mcp_server:
    agent = Agent(name="agent", instructions=instructions, model=model, mcp_servers=[mcp_server])
    with trace("conversation"):
        result = await Runner.run(agent, "My name's Ed. What do you know about me?")
    display(Markdown(result.final_output))
```

### Viewing Traces

- [OpenAI Platform Traces](https://platform.openai.com/traces)

## Type 2: Local MCP Servers with Web Service Calls

### Brave Search MCP Server

This server runs locally but calls the Brave Search API. You'll need a free API key.

**Setup:**
1. Visit [Brave Search API](https://brave.com/search/api/)
2. Set up your account
3. Put your key in the `.env` file under `BRAVE_API_KEY`

### Setting Up Brave Search

```python
env = {"BRAVE_API_KEY": os.getenv("BRAVE_API_KEY")}
params = {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-brave-search"], "env": env}

async with MCPServerStdio(params=params, client_session_timeout_seconds=30) as server:
    mcp_tools = await server.list_tools()

mcp_tools
```

### Using Brave Search for Research

```python
instructions = "You are able to search the web for information and briefly summarize the takeaways."
request = f"Please research the latest news on Amazon stock price and briefly summarize its outlook. \
For context, the current date is {datetime.now().strftime('%Y-%m-%d')}"
model = "gpt-4o-mini"
```

```python
async with MCPServerStdio(params=params, client_session_timeout_seconds=30) as mcp_server:
    agent = Agent(name="agent", instructions=instructions, model=model, mcp_servers=[mcp_server])
    with trace("conversation"):
        result = await Runner.run(agent, request)
    display(Markdown(result.final_output))
```

### Viewing Traces

- [OpenAI Platform Traces](https://platform.openai.com/traces)

## Type 3: Remote MCP Servers

Remote MCP servers (hosted/managed servers) are actually quite rare. There isn't a standard way to discover remote MCP servers, and it's not a common model for using or sharing MCP servers.

### Resources for Remote MCP Servers

- **Anthropic's Remote MCP Servers:** [Anthropic Documentation](https://docs.anthropic.com/en/docs/agents-and-tools/remote-mcp-servers)
  - Note: These are for paid applications with business users

- **CloudFlare's Tooling:** [CloudFlare Remote MCP Server Guide](https://developers.cloudflare.com/agents/guides/remote-mcp-server/)
  - CloudFlare has tooling for creating and deploying your own remote MCP servers, but this is not a common practice

## Polygon.io MCP Server - Financial Market Data

### ⚠️ Important Note

This service for financial market data has both a **FREE plan** and a **PAID plan**. You can use either depending on your needs.

### Part 1: Polygon.io Free Service

**Introduction:**

Polygon.io is a hugely popular financial data provider with both free and paid plans. They also have an MCP Server!

**Resources:**
- [Polygon.io Website](https://polygon.io) - Check out their excellent website and pricing

**Setup Steps:**

1. Sign up for polygon.io (top right)
2. Once signed in, select "Keys" in the left-hand navigation
3. Press the blue "New Key" button
4. Copy the key name
5. Edit your `.env` file and add:
   ```
   POLYGON_API_KEY=xxxx
   ```

### Using Polygon.io Directly

```python
load_dotenv(override=True)
polygon_api_key = os.getenv("POLYGON_API_KEY")
if not polygon_api_key:
    print("POLYGON_API_KEY is not set")
```

```python
from polygon import RESTClient
client = RESTClient(polygon_api_key)
client.get_previous_close_agg("AAPL")[0]
```

### Using the Cached Market Module

I've created a Python module `market.py` that uses this API to look up share prices. The free API is heavily rate-limited, so the function retrieves the entire end-of-day equity market and caches it in our database.

```python
from market import get_share_price
get_share_price("AAPL")
```

### Rate Limiting Solution

```python
# no rate limiting concerns!

for i in range(1000):
    get_share_price("AAPL")
get_share_price("AAPL")
```

### Using the Market MCP Server

Just as we did with `accounts.py`, see `market_server.py`:

```python
params = {"command": "uv", "args": ["run", "market_server.py"]}
async with MCPServerStdio(params=params, client_session_timeout_seconds=60) as server:
    mcp_tools = await server.list_tools()
mcp_tools
```

### Testing the Market MCP Server

```python
instructions = "You answer questions about the stock market."
request = "What's the share price of Apple?"
model = "gpt-4.1-mini"

async with MCPServerStdio(params=params, client_session_timeout_seconds=60) as mcp_server:
    agent = Agent(name="agent", instructions=instructions, model=model, mcp_servers=[mcp_server])
    with trace("conversation"):
        result = await Runner.run(agent, request)
    display(Markdown(result.final_output))
```

### Part 2: Polygon.io Paid Plan (Totally Optional!)

If you're interested, you can subscribe to the monthly plan to get more up-to-date market data and unlimited API calls.

If you do this, you can use the full MCP server that Polygon.io has released to take advantage of all their functionality.

### Using the Full Polygon.io MCP Server

```python
params = {"command": "uvx",
          "args": ["--from", "git+https://github.com/polygon-io/mcp_polygon@v0.1.0", "mcp_polygon"],
          "env": {"POLYGON_API_KEY": polygon_api_key}
          }
async with MCPServerStdio(params=params, client_session_timeout_seconds=60) as server:
    mcp_tools = await server.list_tools()
mcp_tools
```

### Testing with Many Tools

With the $29 monthly plan, we don't have access to some of the APIs, so constraints may be needed. If you have a bigger plan, feel free to remove extra constraints.

```python
instructions = "You answer questions about the stock market."
request = "What's the share price of Apple? Use your get_snapshot_ticker tool to get the latest price."
model = "gpt-4.1-mini"

async with MCPServerStdio(params=params, client_session_timeout_seconds=60) as mcp_server:
    agent = Agent(name="agent", instructions=instructions, model=model, mcp_servers=[mcp_server])
    with trace("conversation"):
        result = await Runner.run(agent, request)
    display(Markdown(result.final_output))
```

### Environment Configuration for Paid Plans

If you decide to use a paid plan, add this to your `.env` file:

```
POLYGON_PLAN=paid
```

For the realtime API:

```
POLYGON_PLAN=realtime
```

### Checking Your Plan Configuration

```python
load_dotenv(override=True)

polygon_plan = os.getenv("POLYGON_PLAN")
is_paid_polygon = polygon_plan == "paid"
is_realtime_polygon = polygon_plan == "realtime"

if is_paid_polygon:
    print("You've chosen to subscribe to the paid Polygon plan, so the code will look at prices on a 15 min delay")
elif is_realtime_polygon:
    print("Wowzer - you've chosen to subscribe to the realtime Polygon plan, so the code will look at realtime prices")
else:
    print("According to your .env file, you've chosen to subscribe to the free Polygon plan, so the code will look at EOD prices")
```

## Summary

In this lab, you've learned about:

1. **Three Types of MCP Servers:**
   - **Local servers** - Everything runs locally (e.g., Memory server)
   - **Local servers with web calls** - Runs locally but calls external APIs (e.g., Brave Search, Polygon.io)
   - **Remote servers** - Hosted/managed servers (less common)

2. **Practical Examples:**
   - Using a knowledge-graph memory system for persistent storage
   - Integrating web search capabilities with Brave Search
   - Working with financial market data via Polygon.io

3. **Configuration Management:**
   - Setting up API keys
   - Handling rate limiting with caching
   - Configuring different service tiers

## Exercises

**Task:** Explore MCP server marketplaces and integrate your own, using all 3 approaches (local, local with web calls, and remote if available).

