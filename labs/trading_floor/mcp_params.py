import sys
from pathlib import Path
import os
from dotenv import load_dotenv

# Add project root to Python path so imports work
_project_root = Path(__file__).parent.parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from labs.accounts_mcp_server.market import is_paid_polygon, is_realtime_polygon

load_dotenv(override=True)

brave_env = {"BRAVE_API_KEY": os.getenv("BRAVE_API_KEY")}
polygon_api_key = os.getenv("POLYGON_API_KEY")

# The MCP server for the Trader to read Market Data

if is_paid_polygon or is_realtime_polygon:
    market_mcp = {
        "command": "uvx",
        "args": ["--from", "git+https://github.com/polygon-io/mcp_polygon@v0.1.0", "mcp_polygon"],
        "env": {"POLYGON_API_KEY": polygon_api_key},
    }
else:
    script_path = Path(__file__).parent.parent / "accounts_mcp_server" / "market_server.py"
    market_mcp = {"command": "uv", "args": ["run", "python", str(script_path)]}


# The full set of MCP servers for the trader: Accounts, Push Notification and the Market

accounts_script_path = Path(__file__).parent.parent / "accounts_mcp_server" / "accounts_server.py"
push_script_path = Path(__file__).parent.parent / "accounts_mcp_server" / "push_server.py"

trader_mcp_server_params = [
    {"command": "uv", "args": ["run", "python", str(accounts_script_path)]},
    {"command": "uv", "args": ["run", "python", str(push_script_path)]},
    market_mcp,
]

# The full set of MCP servers for the researcher: Fetch, Brave Search and Memory


def researcher_mcp_server_params(name: str):
    # Use absolute path for memory database to avoid working directory issues
    memory_dir = _project_root / "memory"
    memory_dir.mkdir(exist_ok=True)  # Ensure directory exists
    memory_db_path = memory_dir / f"{name}.db"
    
    return [
        {"command": "uvx", "args": ["mcp-server-fetch"]},
        {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-brave-search"],
            "env": brave_env,
        },
        {
            "command": "npx",
            "args": ["-y", "mcp-memory-libsql"],
            "env": {"LIBSQL_URL": f"file:{memory_db_path}"},
        },
    ]
