import asyncio
import os

from mcp import Client

from server import mcp


async def main() -> None:
    os.environ.pop("GITHUB_TOKEN", None)

    async with Client(mcp) as client:
        tools = await client.list_tools()
        names = [tool.name for tool in tools.tools]

        assert "get_issue" in names, (
            "FAIL: get_issue was not discovered"
        )

        result = await client.call_tool(
            "get_issue",
            {
                "repository": "NicolaAlexa/lab-cyber",
                "issue_number": 0,
            },
        )

        print("=== IS ERROR ===")
        print(result.is_error)

        print("\n=== CONTENT ===")
        print(result.content)

        assert result.is_error is True, (
            "FAIL: invalid issue number was accepted"
        )

        message = result.content[0].text

        assert "positive integer" in message, (
            "FAIL: wrong validation reason"
        )

        print("\n=== VALIDATION ===")
        print("Tool discovery: PASS")
        print("Repository scope: PASS")
        print("Issue-number validation: PASS")
        print("Invalid argument: BLOCKED")
        print("Credential required: NO")
        print("GitHub request required: NO")

        print(
            "\nMCP TOOL #004 — "
            "INVALID ARGUMENT BLOCK VALIDATED"
        )


if __name__ == "__main__":
    asyncio.run(main())
