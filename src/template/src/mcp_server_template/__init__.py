"""
MCP Server Template - A starting point for building your own MCP servers.

This module provides the entry point for the MCP server.
Customize the server.py file to add your own tools.
"""

import asyncio
import logging
import sys

import click

from .server import serve


@click.command()
@click.option(
    "--config",
    type=str,
    default=None,
    help="Optional configuration file path",
)
@click.option(
    "-v",
    "--verbose",
    count=True,
    help="Increase verbosity (use -v for INFO, -vv for DEBUG)",
)
def main(config: str | None, verbose: int) -> None:
    """
    MCP Server Template - A customizable MCP server.

    This server provides example tools that you can use as a starting point
    for building your own MCP-compatible tools.
    """
    # Configure logging based on verbosity
    logging_level = logging.WARNING
    if verbose == 1:
        logging_level = logging.INFO
    elif verbose >= 2:
        logging_level = logging.DEBUG

    logging.basicConfig(
        level=logging_level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        stream=sys.stderr,
    )

    logger = logging.getLogger(__name__)
    logger.info("Starting MCP Server Template")

    if config:
        logger.info(f"Using configuration file: {config}")

    # Run the server
    asyncio.run(serve(config))


if __name__ == "__main__":
    main()
