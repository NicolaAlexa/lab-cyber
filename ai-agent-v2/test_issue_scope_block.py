import asyncio

from mcp import Client

from server import mcp


UNAUTHORIZED_REPOSITORY = (
    "NicolaAlexa/Humankind-AI-Technology"
)


async def main() -> None:
    async with Client(mcp) as client:
        tools = await client.list_tools()
        names = [tool.name for tool in tools.tools]

        assert "list_issues" in names, (
            "FAIL: list_issues was not discovered"
        )

        result = await client.call_tool(
            "list_issues",
            {
                "repository": UNAUTHORIZED_REPOSITORY,
            },
        )

        print("=== IS ERROR ===")
        print(result.is_error)

        print("\n=== CONTENT ===")
        print(result.content)

        assert result.is_error is True, (
            "FAIL: unauthorized repository was not blocked"
        )

        message = result.content[0].text

        assert "outside authorized scope" in message, (
            "FAIL: wrong rejection reason"
        )

        print("\n=== VALIDATION ===")
        print("Tool discovery: PASS")
        print("Argument validation: PASS")
        print("Unauthorized repository: BLOCKED")
        print("GitHub request required: NO")

        print(
            "\nMCP TOOL #003 — "
            "ARGUMENT SCOPE BLOCK VALIDATED"
        )


if __name__ == "__main__":
    asyncio.run(main())
