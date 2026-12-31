
import asyncio
import json
import os
import traceback
from pathlib import Path

from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


BACKEND_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BACKEND_DIR / ".env")

MCP_URL = os.getenv("ALUMNX_MCP_URL")

ALLOWED_TOOLS = {
    "search_jobs_by_keyword",
    "search_jobs_by_resume",
    "get_recent_jobs",
    "get_alumni_jobs",
}


async def main():
    if not MCP_URL:
        print("ERROR: ALUMNX_MCP_URL not found in backend/.env")
        return

    try:
        print("Connecting to Alumnx MCP server...")

        async with streamable_http_client(MCP_URL) as streams:
            read_stream, write_stream = streams

            async with ClientSession(
                read_stream,
                write_stream
            ) as session:

                await session.initialize()

                print("\nConnected successfully!")

                tools_response = await session.list_tools()

                print("\nInspecting permitted tools...\n")

                for tool in tools_response.tools:
                    if tool.name not in ALLOWED_TOOLS:
                        continue

                    print("=" * 60)
                    print("Tool:", tool.name)
                    print("Input Schema:")

                    print(
                        json.dumps(
                            tool.input_schema,
                            indent=4
                        )
                    )

                print("\nSchema inspection completed.")

    except Exception as error:
        print("\nMCP inspection failed.")
        print("Error type:", type(error).__name__)
        print("Error details:", str(error))

        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
