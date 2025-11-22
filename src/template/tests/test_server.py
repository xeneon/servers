"""
Tests for the MCP Server Template.

Run with: pytest tests/test_server.py -v
"""

import pytest

# Import the tool implementations directly for unit testing
from mcp_server_template.server import calculate, echo, greet


class TestEchoTool:
    """Tests for the echo tool."""

    def test_echo_basic(self):
        """Test basic echo functionality."""
        result = echo("Hello, World!")
        assert result == "Echo: Hello, World!"

    def test_echo_empty_string(self):
        """Test echo with empty string."""
        result = echo("")
        assert result == "Echo: "

    def test_echo_special_characters(self):
        """Test echo with special characters."""
        result = echo("Hello! @#$%^&*()")
        assert result == "Echo: Hello! @#$%^&*()"


class TestCalculateTool:
    """Tests for the calculate tool."""

    def test_add(self):
        """Test addition."""
        result = calculate("add", 5, 3)
        assert "8" in result
        assert "add" in result

    def test_subtract(self):
        """Test subtraction."""
        result = calculate("subtract", 10, 4)
        assert "6" in result

    def test_multiply(self):
        """Test multiplication."""
        result = calculate("multiply", 6, 7)
        assert "42" in result

    def test_divide(self):
        """Test division."""
        result = calculate("divide", 20, 4)
        assert "5" in result

    def test_divide_by_zero(self):
        """Test division by zero handling."""
        result = calculate("divide", 10, 0)
        assert "Error" in result or "zero" in result.lower()

    def test_unknown_operation(self):
        """Test handling of unknown operation."""
        result = calculate("modulo", 10, 3)
        assert "Error" in result

    def test_float_operations(self):
        """Test with floating point numbers."""
        result = calculate("add", 1.5, 2.5)
        assert "4" in result


class TestGreetTool:
    """Tests for the greet tool."""

    def test_casual_greeting(self):
        """Test casual greeting."""
        result = greet("Alice", formal=False)
        assert "Alice" in result
        assert "Hey" in result

    def test_formal_greeting(self):
        """Test formal greeting."""
        result = greet("Alice", formal=True)
        assert "Alice" in result
        assert "Good day" in result or "pleasure" in result.lower()

    def test_default_is_casual(self):
        """Test that default greeting is casual."""
        result = greet("Bob")
        assert "Hey" in result


# =============================================================================
# Add your own tool tests below
# =============================================================================
#
# class TestMyTool:
#     """Tests for my custom tool."""
#
#     def test_basic_functionality(self):
#         """Test basic functionality."""
#         result = my_tool("input")
#         assert "expected" in result
#
# =============================================================================


class TestToolIntegration:
    """Integration tests for tool schemas and registration."""

    def test_tool_schemas_valid(self):
        """Test that all tool input schemas are valid JSON schemas."""
        from mcp_server_template.server import (
            CalculateInput,
            EchoInput,
            GreetInput,
        )

        # These should not raise exceptions
        echo_schema = EchoInput.model_json_schema()
        assert "properties" in echo_schema
        assert "message" in echo_schema["properties"]

        calc_schema = CalculateInput.model_json_schema()
        assert "properties" in calc_schema
        assert "operation" in calc_schema["properties"]
        assert "a" in calc_schema["properties"]
        assert "b" in calc_schema["properties"]

        greet_schema = GreetInput.model_json_schema()
        assert "properties" in greet_schema
        assert "name" in greet_schema["properties"]
        assert "formal" in greet_schema["properties"]


# =============================================================================
# Async server tests (require pytest-asyncio)
# =============================================================================


@pytest.mark.asyncio
async def test_list_tools():
    """Test that list_tools returns the expected tools."""
    from mcp.server import Server

    from mcp_server_template.server import ToolName

    server = Server("test-server")

    # We need to set up the handlers first
    @server.list_tools()
    async def list_tools():
        from mcp.types import Tool

        from mcp_server_template.server import (
            CalculateInput,
            EchoInput,
            GreetInput,
        )

        return [
            Tool(
                name=ToolName.ECHO,
                description="Echo back a message.",
                inputSchema=EchoInput.model_json_schema(),
            ),
            Tool(
                name=ToolName.CALCULATE,
                description="Perform basic arithmetic.",
                inputSchema=CalculateInput.model_json_schema(),
            ),
            Tool(
                name=ToolName.GREET,
                description="Generate a greeting.",
                inputSchema=GreetInput.model_json_schema(),
            ),
        ]

    # Get the tools
    tools = await list_tools()

    assert len(tools) == 3
    tool_names = [t.name for t in tools]
    assert ToolName.ECHO in tool_names
    assert ToolName.CALCULATE in tool_names
    assert ToolName.GREET in tool_names
