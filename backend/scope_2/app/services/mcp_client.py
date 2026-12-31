
import os
import asyncio
from pathlib import Path

from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


BACKEND_DIR = Path(__file__).resolve().parents[3]
load_dotenv(BACKEND_DIR / ".env")

MCP_URL = os.getenv("ALUMNX_MCP_URL")

MCP_TIMEOUT_SECONDS = 30


ALLOWED_TOOLS = {
    "search_jobs_by_resume",
    "search_jobs_by_keyword",
    "get_recent_jobs",
    "get_alumni_jobs"
}


def get_error_details(error):
    """Extract nested errors without requiring Python 3.11."""

    nested_errors = getattr(error, "exceptions", None)

    if nested_errors:
        return "\n".join(
            get_error_details(item)
            for item in nested_errors
        )

    message = str(error)

    if MCP_URL:
        message = message.replace(
            MCP_URL,
            "[REDACTED MCP URL]"
        )

    return f"{type(error).__name__}: {message}"


async def _execute_mcp_tool(tool_name, arguments):
    """Connect to MCP and execute one permitted tool."""

    async with streamable_http_client(MCP_URL) as streams:
        read_stream, write_stream = streams

        async with ClientSession(
            read_stream,
            write_stream
        ) as session:

            await session.initialize()

            result = await session.call_tool(
                tool_name,
                arguments=arguments
            )

            is_error = getattr(
                result,
                "is_error",
                getattr(result, "isError", False)
            )

            if is_error:
                raise RuntimeError(
                    f"MCP tool returned an error: {result.content}"
                )

            structured_content = getattr(
                result,
                "structured_content",
                None
            )

            content = []

            for item in (result.content or []):
                item_text = getattr(item, "text", None)

                if item_text is not None:
                    content.append(item_text)

            return {
                "tool": tool_name,
                "structured_content": structured_content,
                "content": content
            }


async def call_mcp_tool(tool_name, arguments=None):
    """Execute an allowed read-only Alumnx Jobs MCP tool."""

    if not MCP_URL:
        raise ValueError(
            "ALUMNX_MCP_URL is missing from backend/.env"
        )

    if tool_name not in ALLOWED_TOOLS:
        raise ValueError(
            f"MCP tool '{tool_name}' is not permitted."
        )

    arguments = arguments or {}

    try:
        return await asyncio.wait_for(
            _execute_mcp_tool(
                tool_name,
                arguments
            ),
            timeout=MCP_TIMEOUT_SECONDS
        )

    except asyncio.TimeoutError as error:
        raise RuntimeError(
            f"MCP tool '{tool_name}' timed out after "
            f"{MCP_TIMEOUT_SECONDS} seconds."
        ) from error

    except Exception as error:
        details = get_error_details(error)

        raise RuntimeError(
            f"MCP tool '{tool_name}' failed: {details}"
        ) from error
