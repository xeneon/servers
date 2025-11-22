# MCP Server Template

A template for creating Model Context Protocol (MCP) servers in Python. Use this as a starting point to build your own custom tools.

## Quick Start

### 1. Copy and Rename

```bash
# Copy the template
cp -r src/template src/my-server

# Rename the package directory
mv src/my-server/src/mcp_server_template src/my-server/src/mcp_server_myserver

# Update references in files (see "Customization" section below)
```

### 2. Install Dependencies

```bash
cd src/my-server

# Using uv (recommended)
uv sync

# Or using pip
pip install -e .
```

### 3. Run the Server

```bash
# Direct execution
mcp-server-template

# Or as a module
python -m mcp_server_template

# With verbose logging
mcp-server-template -vv
```

## Customization

### Step 1: Update Project Metadata

Edit `pyproject.toml`:
- Change `name` from `"mcp-server-template"` to `"mcp-server-yourname"`
- Update `description`, `authors`, and `keywords`
- Update the script entry point:
  ```toml
  [project.scripts]
  mcp-server-yourname = "mcp_server_yourname:main"
  ```

### Step 2: Rename the Package

1. Rename `src/mcp_server_template/` to `src/mcp_server_yourname/`
2. Update imports in:
   - `__main__.py`: `from mcp_server_yourname import main`
   - `__init__.py`: `from .server import serve`

### Step 3: Add Your Tools

Edit `server.py` to add your own tools:

#### A. Define Input Schema

```python
class MyToolInput(BaseModel):
    """Input schema for my custom tool."""

    param1: str = Field(
        ...,  # Required
        description="Description shown to the LLM",
    )
    param2: int = Field(
        default=10,
        description="Optional parameter with default",
    )
```

#### B. Add Tool Name to Enum

```python
class ToolName(str, Enum):
    ECHO = "echo"
    CALCULATE = "calculate"
    GREET = "greet"
    MY_TOOL = "my_tool"  # Add this
```

#### C. Implement Tool Logic

```python
def my_tool(param1: str, param2: int = 10) -> str:
    """Your tool's implementation."""
    # Your logic here
    return f"Result: {param1} with {param2}"
```

#### D. Register the Tool

In `list_tools()`:
```python
Tool(
    name=ToolName.MY_TOOL,
    description="Clear description of what your tool does",
    inputSchema=MyToolInput.model_json_schema(),
),
```

#### E. Handle Tool Calls

In `call_tool()`:
```python
case ToolName.MY_TOOL:
    result = my_tool(
        arguments["param1"],
        arguments.get("param2", 10),
    )
```

## Project Structure

```
template/
├── pyproject.toml              # Project config & dependencies
├── .python-version             # Python version (3.10+)
├── Dockerfile                  # Container support
├── README.md                   # This file
├── src/
│   └── mcp_server_template/
│       ├── __init__.py         # CLI entry point (click)
│       ├── __main__.py         # Module execution support
│       ├── server.py           # Server & tool definitions
│       └── py.typed            # Type hints marker
└── tests/
    └── test_server.py          # Test suite
```

## Adding More Features

### Resources

Resources expose data to the LLM:

```python
@server.list_resources()
async def list_resources() -> list[Resource]:
    return [
        Resource(
            uri="file:///data/config.json",
            name="Configuration",
            description="Server configuration file",
            mimeType="application/json",
        ),
    ]

@server.read_resource()
async def read_resource(uri: str) -> str:
    if uri == "file:///data/config.json":
        return json.dumps({"setting": "value"})
    raise ValueError(f"Unknown resource: {uri}")
```

### Prompts

Prompts provide reusable templates:

```python
from mcp.types import Prompt, PromptArgument, GetPromptResult, PromptMessage

@server.list_prompts()
async def list_prompts() -> list[Prompt]:
    return [
        Prompt(
            name="summarize",
            description="Summarize the given text",
            arguments=[
                PromptArgument(
                    name="text",
                    description="Text to summarize",
                    required=True,
                ),
            ],
        ),
    ]

@server.get_prompt()
async def get_prompt(name: str, arguments: dict) -> GetPromptResult:
    if name == "summarize":
        return GetPromptResult(
            messages=[
                PromptMessage(
                    role="user",
                    content=TextContent(
                        type="text",
                        text=f"Please summarize: {arguments['text']}",
                    ),
                ),
            ],
        )
    raise ValueError(f"Unknown prompt: {name}")
```

## Configuration

### Claude Desktop

Add to your Claude Desktop config (`~/Library/Application Support/Claude/claude_desktop_config.json` on macOS):

```json
{
  "mcpServers": {
    "my-server": {
      "command": "mcp-server-yourname",
      "args": ["-v"]
    }
  }
}
```

### With UV

```json
{
  "mcpServers": {
    "my-server": {
      "command": "uv",
      "args": [
        "--directory",
        "/path/to/your/server",
        "run",
        "mcp-server-yourname"
      ]
    }
  }
}
```

## Development

### Install Dev Dependencies

```bash
uv sync --dev
```

### Run Tests

```bash
pytest
```

### Type Checking

```bash
pyright
```

### Linting

```bash
ruff check .
ruff format .
```

### Build Docker Image

```bash
docker build -t mcp-server-yourname .
docker run mcp-server-yourname
```

## Example Tools Included

| Tool | Description |
|------|-------------|
| `echo` | Returns the input message (useful for testing) |
| `calculate` | Basic arithmetic (add, subtract, multiply, divide) |
| `greet` | Generates formal or casual greetings |

## Tips

1. **Clear Descriptions**: Tool descriptions are shown to the LLM - make them clear and specific
2. **Validate Input**: Use Pydantic Field validators for complex requirements
3. **Handle Errors**: Return user-friendly error messages
4. **Log Liberally**: Use the logger for debugging (logs go to stderr)
5. **Test Thoroughly**: Write tests for your tool implementations

## License

MIT
