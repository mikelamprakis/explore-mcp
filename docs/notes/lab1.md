# Lab 1: Introduction to Model Context Protocol (MCP)

## Getting Started

### Imports

```python
from dotenv import load_dotenv
from agents import Agent, Runner, trace
from agents.mcp import MCPServerStdio
import os
```

### Environment Setup

```python
load_dotenv(override=True)
```

## Using MCP in OpenAI Agents SDK

The process involves three main steps:

1. **Create a Client**
2. **Have it spawn a server**
3. **Collect the tools that the server can use**

### Special Note - SDK Version Updates

⚠️ **Important:** OpenAI Agents SDK recently upgraded and made a breaking change. If you've upgraded the package yourself, you might encounter errors about missing positional arguments.

**If you get this error, make these changes:**
- Replace `await server.list_tools()` with `await server.session.list_tools()`
- Change the last line from `fetch_tools` to `fetch_tools.tools`
- Apply this change every time you encounter this error

### Example: Using the Fetch MCP Server

```python
fetch_params = {"command": "uvx", "args": ["mcp-server-fetch"]}

async with MCPServerStdio(params=fetch_params, client_session_timeout_seconds=60) as server:
    fetch_tools = await server.list_tools()

fetch_tools
```

## Extra Installation Step - Node and Playwright

The next MCP tool uses Node.js (the JavaScript server) and requires the `npx` command to be installed on your computer.

**Setup Instructions:**
- [Node and Playwright Setup](../setup/SETUP-node.md)

⚠️ **If the next cell hangs, see the important troubleshooting at the end of the SETUP-node instructions linked above.**

## JavaScript-Based MCP Servers

### Playwright MCP Server

```python
playwright_params = {"command": "npx", "args": ["@playwright/mcp@latest"]}

async with MCPServerStdio(params=playwright_params, client_session_timeout_seconds=60) as server:
    playwright_tools = await server.list_tools()

playwright_tools
```

### Filesystem MCP Server

```python
sandbox_path = os.path.abspath(os.path.join(os.getcwd(), "sandbox"))
files_params = {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem", sandbox_path]}

async with MCPServerStdio(params=files_params, client_session_timeout_seconds=60) as server:
    file_tools = await server.list_tools()

file_tools
```

## Creating an Agent with MCP Tools

Now let's bring it all together by creating an agent that uses multiple MCP servers:

```python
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
```

## Viewing Traces

After running your agent, you can view detailed traces of its execution:

- [OpenAI Platform Traces](https://platform.openai.com/traces)

## MCP Marketplaces and Resources

Explore these MCP marketplaces and community resources to discover more MCP servers:

### Marketplaces
- [MCP.so](https://mcp.so)
- [Glama.ai MCP](https://glama.ai/mcp)
- [Smithery.ai](https://smithery.ai/)

### Community Resources
- [HuggingFace: Top 11 Essential MCP Libraries](https://huggingface.co/blog/LLMhacker/top-11-essential-mcp-libraries)
- [HuggingFace: MCP Community Article](https://huggingface.co/blog/Kseniase/mcp)

## Summary

In this lab, you've learned:
- How to set up and use MCP servers with OpenAI Agents SDK
- How to use multiple MCP servers simultaneously
- How to create agents that leverage MCP tools for web browsing and file operations
- Where to find additional MCP servers and resources

This foundation will prepare you for the more advanced MCP concepts covered in the subsequent labs.

