"""
MCP Server Implementation - Core server logic and tool definitions.

This is the main file you'll modify to add your own tools.
Follow the patterns below to create new tools.
"""

import logging
from enum import Enum

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool
from pydantic import BaseModel, Field

# Initialize logger
logger = logging.getLogger(__name__)


# =============================================================================
# TOOL INPUT SCHEMAS
# =============================================================================
# Define Pydantic models for each tool's input arguments.
# These are automatically converted to JSON schemas for the MCP protocol.
#
# Tips:
# - Use Field() to add descriptions that help the LLM understand the parameter
# - Set default values where appropriate
# - Use proper Python types for validation
# =============================================================================


class EchoInput(BaseModel):
    """Input schema for the echo tool."""

    message: str = Field(
        ...,  # Required field
        description="The message to echo back",
    )


class CalculateInput(BaseModel):
    """Input schema for the calculate tool."""

    operation: str = Field(
        ...,
        description="The operation to perform: 'add', 'subtract', 'multiply', or 'divide'",
    )
    a: float = Field(
        ...,
        description="The first number",
    )
    b: float = Field(
        ...,
        description="The second number",
    )


class GreetInput(BaseModel):
    """Input schema for the greet tool."""

    name: str = Field(
        ...,
        description="The name of the person to greet",
    )
    formal: bool = Field(
        default=False,
        description="Whether to use formal greeting",
    )


# =============================================================================
# TOOL NAMES ENUM
# =============================================================================
# Using an enum prevents typos and makes refactoring easier.
# Add your tool names here.
# =============================================================================


class ToolName(str, Enum):
    """Enum of available tool names."""

    ECHO = "echo"
    CALCULATE = "calculate"
    GREET = "greet"
    # Add your tool names here:
    # MY_TOOL = "my_tool"


# =============================================================================
# TOOL IMPLEMENTATIONS
# =============================================================================
# Implement the actual logic for each tool here.
# Keep these functions pure and focused on the task.
# =============================================================================


def echo(message: str) -> str:
    """Echo back the provided message."""
    logger.debug(f"Echo called with message: {message}")
    return f"Echo: {message}"


def calculate(operation: str, a: float, b: float) -> str:
    """Perform a basic arithmetic calculation."""
    logger.debug(f"Calculate called: {a} {operation} {b}")

    operations = {
        "add": lambda x, y: x + y,
        "subtract": lambda x, y: x - y,
        "multiply": lambda x, y: x * y,
        "divide": lambda x, y: x / y if y != 0 else "Error: Division by zero",
    }

    if operation not in operations:
        return f"Error: Unknown operation '{operation}'. Use: add, subtract, multiply, divide"

    result = operations[operation](a, b)
    return f"{a} {operation} {b} = {result}"


def greet(name: str, formal: bool = False) -> str:
    """Generate a greeting for the given name."""
    logger.debug(f"Greet called for: {name} (formal={formal})")

    if formal:
        return f"Good day, {name}. It is a pleasure to make your acquaintance."
    return f"Hey {name}! Nice to meet you!"


# =============================================================================
# SERVER SETUP
# =============================================================================
# This is where the MCP server is configured and tools are registered.
# =============================================================================


async def serve(config_path: str | None = None) -> None:
    """
    Start the MCP server.

    Args:
        config_path: Optional path to a configuration file.
    """
    logger.info("Initializing MCP server")

    # Create the server instance
    server = Server("mcp-server-template")

    # Optional: Load configuration if provided
    if config_path:
        logger.info(f"Loading configuration from: {config_path}")
        # Add your configuration loading logic here
        # config = load_config(config_path)

    # -------------------------------------------------------------------------
    # REGISTER TOOLS
    # -------------------------------------------------------------------------
    # The list_tools handler tells the client what tools are available.
    # Each tool needs:
    #   - name: Unique identifier (use the enum)
    #   - description: Clear explanation of what the tool does (shown to LLM)
    #   - inputSchema: JSON schema for the tool's parameters
    # -------------------------------------------------------------------------

    @server.list_tools()
    async def list_tools() -> list[Tool]:
        """Return the list of available tools."""
        return [
            Tool(
                name=ToolName.ECHO,
                description="Echo back a message. Useful for testing the connection.",
                inputSchema=EchoInput.model_json_schema(),
            ),
            Tool(
                name=ToolName.CALCULATE,
                description="Perform basic arithmetic operations (add, subtract, multiply, divide).",
                inputSchema=CalculateInput.model_json_schema(),
            ),
            Tool(
                name=ToolName.GREET,
                description="Generate a greeting for someone. Can be formal or casual.",
                inputSchema=GreetInput.model_json_schema(),
            ),
            # Add your tools here:
            # Tool(
            #     name=ToolName.MY_TOOL,
            #     description="Description of what your tool does",
            #     inputSchema=MyToolInput.model_json_schema(),
            # ),
        ]

    # -------------------------------------------------------------------------
    # HANDLE TOOL CALLS
    # -------------------------------------------------------------------------
    # The call_tool handler executes the requested tool with given arguments.
    # Use match/case to route to the appropriate implementation.
    # -------------------------------------------------------------------------

    @server.call_tool()
    async def call_tool(name: str, arguments: dict) -> list[TextContent]:
        """Handle tool execution requests."""
        logger.info(f"Tool called: {name} with arguments: {arguments}")

        try:
            match name:
                case ToolName.ECHO:
                    result = echo(arguments["message"])

                case ToolName.CALCULATE:
                    result = calculate(
                        arguments["operation"],
                        arguments["a"],
                        arguments["b"],
                    )

                case ToolName.GREET:
                    result = greet(
                        arguments["name"],
                        arguments.get("formal", False),
                    )

                # Add your tool handlers here:
                # case ToolName.MY_TOOL:
                #     result = my_tool_function(arguments["param1"])

                case _:
                    raise ValueError(f"Unknown tool: {name}")

            logger.debug(f"Tool result: {result}")
            return [TextContent(type="text", text=result)]

        except KeyError as e:
            error_msg = f"Missing required argument: {e}"
            logger.error(error_msg)
            return [TextContent(type="text", text=f"Error: {error_msg}")]

        except Exception as e:
            error_msg = f"Tool execution failed: {e}"
            logger.error(error_msg, exc_info=True)
            return [TextContent(type="text", text=f"Error: {error_msg}")]

    # -------------------------------------------------------------------------
    # START THE SERVER
    # -------------------------------------------------------------------------
    # The server communicates via stdio (standard input/output).
    # This is the standard transport for MCP servers.
    # -------------------------------------------------------------------------

    logger.info("Starting server on stdio transport")
    options = server.create_initialization_options()

    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, options)
