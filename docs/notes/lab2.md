# Lab 2: Creating Your Own MCP Server and Client

## Module Overview

This lab teaches you how to create and use your own MCP Server and MCP Client. While MCP makes it easy to share and use other MCP servers, creating your own involves some work, but it's a valuable skill to master.

## Getting Started

### Imports

```python
from dotenv import load_dotenv
from agents import Agent, Runner, trace
from agents.mcp import MCPServerStdio
from IPython.display import display, Markdown

load_dotenv(override=True)
```

## Working with the Accounts Module

We'll be working with an accounts system that manages trading accounts. Let's start by exploring the `Account` class:

```python
from accounts import Account
```

### Creating and Using an Account

```python
account = Account.get("Ed")
account
```

### Performing Transactions

```python
account.buy_shares("AMZN", 3, "Because this bookstore website looks promising")
```

### Viewing Account Information

```python
account.report()
```

```python
account.list_transactions()
```

## Creating an MCP Server

Now we'll create our own MCP server using the accounts functionality. The server is implemented in `accounts_server.py`.

### Using the Accounts MCP Server

```python
# Now let's use our accounts server as an MCP server

params = {"command": "uv", "args": ["run", "accounts_server.py"]}
async with MCPServerStdio(params=params, client_session_timeout_seconds=30) as server:
    mcp_tools = await server.list_tools()
```

### Viewing Available Tools

```python
mcp_tools
```

## Using the MCP Server with an Agent

Now let's create an agent that uses our custom MCP server:

```python
instructions = "You are able to manage an account for a client, and answer questions about the account."
request = "My name is Ed and my account is under the name Ed. What's my balance and my holdings?"
model = "gpt-4.1-mini"
```

```python
async with MCPServerStdio(params=params, client_session_timeout_seconds=30) as mcp_server:
    agent = Agent(name="account_manager", instructions=instructions, model=model, mcp_servers=[mcp_server])
    with trace("account_manager"):
        result = await Runner.run(agent, request)
    display(Markdown(result.final_output))
```

## Building Your Own MCP Client

Now let's explore how to build a custom MCP client that can interact with MCP servers directly:

```python
from accounts_client import get_accounts_tools_openai, read_accounts_resource, list_accounts_tools

mcp_tools = await list_accounts_tools()
print(mcp_tools)
openai_tools = await get_accounts_tools_openai()
print(openai_tools)
```

### Using the MCP Client with an Agent

```python
request = "My name is Ed and my account is under the name Ed. What's my balance?"

with trace("account_mcp_client"):
    agent = Agent(name="account_manager", instructions=instructions, model=model, tools=openai_tools)
    result = await Runner.run(agent, request)
    display(Markdown(result.final_output))
```

### Reading Resources

MCP clients can also read resources from servers:

```python
context = await read_accounts_resource("ed")
print(context)
```

### Verifying Account State

```python
from accounts import Account
Account.get("ed").report()
```

## Exercises

### Exercise 1: Create Your Own MCP Server

**Task:** Make your own MCP Server! Create a simple function to return the current date, and expose it as a tool so that an Agent can tell you today's date.

### Exercise 2: Create Your Own MCP Client (Harder - Optional)

**Task:** Make an MCP Client, and use a native OpenAI call (without the Agents SDK) to use your tool via your client.

## Summary

In this lab, you've learned:

1. **How to create an MCP Server:**
   - Understanding the structure of MCP servers
   - Implementing server functionality in Python
   - Exposing tools through the MCP protocol

2. **How to use your MCP Server:**
   - Connecting to your server using `MCPServerStdio`
   - Listing available tools
   - Using the server with OpenAI Agents SDK

3. **How to create an MCP Client:**
   - Building a client that can interact with MCP servers
   - Converting MCP tools to OpenAI-compatible tools
   - Using the client with agents

4. **Working with Resources:**
   - Reading resources from MCP servers
   - Understanding the difference between tools and resources

This knowledge will be essential as you build more complex MCP integrations in the following labs.

