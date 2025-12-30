# Lab 5: The Grand Finale - Autonomous Trading Team

## Module Overview

Welcome to the final lab! This is the culmination of everything you've learned about MCP and autonomous agents.

## Project: Autonomous Traders

An equity trading simulation with:
- **4 Traders** - Each with unique investment strategies
- **1 Researcher** - Providing market intelligence
- **44 MCP servers** with tools and resources

Time to add a team of traders!

## Adding More MCP Servers

### 🔧 Adding More and More MCP Servers

Over time, the plan is to keep adding MCP Servers, agents, and functionality - and you should too! For now, Push Notification has been added since it's been a recurring theme through the course.

## Introducing Our Four Traders

We have four traders, each inspired by titans of the industry:

1. **Warren** - In homage to Warren Buffett
2. **George** - In homage to George Soros
3. **Ray** - In homage to Ray Dalio
4. **Cathie** - In homage to Cathie Wood

### Investment Strategies

They have initial investment strategies inspired by their namesakes, but they have the autonomy to change their own strategy over time if they wish, using a tool.

**Check out the file `reset.py` to read their initial investment theses.**

### Resetting Traders

```python
# Now, set our traders to the starting point - uncomment the line to reset..

from reset import reset_traders
# reset_traders()
```

## Revealing the Final Changes

### New MCP Servers

Some new MCP servers have been added - memory and push notification. Take a look at:
- `mcp_params.py` - MCP server configurations
- `push_server.py` - Push notification server

### Custom Tracer Integration

OpenAI Agents SDK has a nice feature that allows you to integrate with their Tracing code, so you can monitor Trace messages in code.

**See `tracers.py`** - A custom tracer has been written that records Trader activity and stores it in the database, so we can surface the Traders' inner thoughts on our UI.

## Part 1: Setting Up the User Interface

### Environment Variables

First, there are some settings you can optionally add to your `.env` file:

```
RUN_EVERY_N_MINUTES=60
```
This determines how often the trader agents are run. It defaults to every 60 minutes if not specified.

```
RUN_EVEN_WHEN_MARKET_IS_CLOSED=False
```
This determines if the traders should still run out of hours. It defaults to False if not specified.

```
USE_MANY_MODELS=False
```
This determines whether to use DeepSeek, Gemini, and Grok in addition to OpenAI, using DeepSeek API and OpenRouter. It defaults to False if not specified, in which case `gpt-4o-mini` is used throughout.

### Running the UI

1. Take a look at the UI code in `app.py`

2. Open a new terminal (Shift + Ctrl + Backtick)

3. Change to this directory:
   ```bash
   cd 6_mcp
   ```

4. Run:
   ```bash
   uv run app.py
   ```

5. Enjoy the user interface!

## Part 2: The Trading Floor Engine

### The Trading Floor

Now go and look at the engine: **`trading_floor.py`**

It has the super-simple loop that's where the magic happens:

```python
while True:
    await asyncio.gather(*[trader.run() for trader in traders])
    await asyncio.sleep(RUN_EVERY_N_MINUTES * 60)
```

You'll also see how it looks for the environment variables.

### Running the Trading Floor

1. Open a new terminal (Shift + Ctrl + Backtick, or press the Plus on the top right of the Terminals below)

2. Change to this directory:
   ```bash
   cd 6_mcp
   ```

3. Run:
   ```bash
   uv run trading_floor.py
   ```

4. Watch your user interface - see your trading team in action!

## ⚠️ Important Reminder

### Monitor Your APIs

**One last reminder to monitor your APIs:**

This will run on a loop, every hour, or however you specified. You should watch your API usage, and stop this running when you've had enough!

Many find themselves watching this happily for hours - and hopefully you will too! This is a huge project that showcases the power of Autonomous Agents.

## 🎉 Thank You!

### THANK YOU SO SO MUCH!

You've reached the conclusion! Thank you for sticking with it all the way to the end.

### Course Rating

If you're able to rate the course on Udemy, it would be greatly appreciated. It's the most important way that Udemy decides whether to show the course to others, and it makes a massive difference.

### Stay in Touch

Please do stay in touch and share your journey in this extraordinary field in these extraordinary times.

- **LinkedIn:** [Connect with Ed Donner](https://www.linkedin.com/in/eddonner/)
- If you wanted to post about your accomplishment on the course, please tag and I'll weigh in to increase your exposure.


## Summary

In this final lab, you've:

1. **Seen the Complete System:**
   - Four autonomous traders with unique strategies
   - A researcher providing market intelligence
   - 44 MCP servers providing tools and resources

2. **Learned About Advanced Features:**
   - Custom tracers for monitoring agent activity
   - Push notifications for real-time updates
   - Memory systems for persistent knowledge

3. **Built a Production-Ready System:**
   - User interface for monitoring
   - Trading floor engine for autonomous operation
   - Configuration through environment variables

4. **Understood the Full Power of MCP:**
   - Combining multiple MCP servers
   - Creating complex agent workflows
   - Building autonomous systems that operate independently

## What You've Accomplished

Throughout these labs, you've learned:

- **Lab 1:** Introduction to MCP and using existing MCP servers
- **Lab 2:** Creating your own MCP servers and clients
- **Lab 3:** Exploring different types of MCP servers (local, local with web calls, remote)
- **Lab 4:** Building a single autonomous trading agent
- **Lab 5:** Creating a complete autonomous trading team with UI

You now have the knowledge and skills to:
- Use MCP servers in your projects
- Create custom MCP servers
- Build complex autonomous agent systems
- Integrate multiple tools and resources
- Monitor and manage agent behavior

![img.png](img.png)