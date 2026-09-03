import asyncio
import os

from mcp import Client

from server import mcp


async def main() -> None:
    os.environ.pop("GITHUB_TOKEN", None)

    async with Client(mcp) as client:
        tools = await client.list_tools()
        names = [tool.name for tool in tools.tools]

        assert "search_issues" in names, (
            "FAIL: search_issues was not discovered"
        )

        result = await client.call_tool(
            "search_issues",
            {
                "repository": "NicolaAlexa/lab-cyber",
                "search_text": (
                    "MCP repo:NicolaAlexa/Humankind-AI-Technology"
                ),
            },
        )

        print("=== IS ERROR ===")
        print(result.is_error)

        print("\n=== CONTENT ===")
        print(result.content)

        assert result.is_error is True, (
            "FAIL: unsafe search text was accepted"
        )

        message = result.content[0].text

        assert "Search text must contain only" in message, (
            "FAIL: incorrect rejection reason"
        )

        print("\n=== VALIDATION ===")
        print("Tool discovery: PASS")
        print("Repository scope: PASS")
        print("Search-text validation: PASS")
        print("Qualifier injection: BLOCKED")
        print("Credential required: NO")
        print("GitHub request required: NO")

        print(
            "\nMCP TOOL #005 — "
            "SEARCH QUERY INJECTION BLOCK VALIDATED"
        )


if __name__ == "__main__":
    asyncio.run(main())
