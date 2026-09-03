import asyncio
import os

from mcp import Client

from server import mcp


async def main() -> None:
    # Remove the token only from this test process.
    os.environ.pop("GITHUB_TOKEN", None)

    async with Client(mcp) as client:
        tools = await client.list_tools()
        tool_names = [tool.name for tool in tools.tools]

        print("=== TOOL DISCOVERY ===")
        print(tool_names)

        assert "list_repositories" in tool_names, (
            "FAIL: list_repositories was not discovered"
        )

        result = await client.call_tool(
            "list_repositories",
            {}
        )

        print("\n=== RESULT ===")
        print(result)

        print("\n=== CONTENT ===")
        print(result.content)

        print("\n=== IS ERROR ===")
        print(result.is_error)

        assert result.is_error is True, (
            "FAIL: tool should fail when GITHUB_TOKEN is absent"
        )

        print("\n=== VALIDATION ===")
        print("Tool discovery: PASS")
        print("Missing-token failure: PASS")
        print("Fail-closed behavior: PASS")

        print("\nNEGATIVE TEST — NO TOKEN — VALIDATED")


if __name__ == "__main__":
    asyncio.run(main())
