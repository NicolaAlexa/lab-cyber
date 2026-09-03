import asyncio

from mcp import Client

from server import mcp


EXPECTED_STATUS = {
    "agent": "AI AGENT V2",
    "policy": "READ-ONLY",
    "checkpoint": "06",
    "status": "learning-lab",
}


async def main() -> None:
    async with Client(mcp) as client:

        # Discover tools
        tools = await client.list_tools()
        tool_names = [tool.name for tool in tools.tools]

        print("=== TOOLS DISCOVERED ===")
        for name in tool_names:
            print(f"- {name}")

        assert "get_agent_status" in tool_names, (
            "FAIL: get_agent_status was not discovered"
        )

        # Call tool
        result = await client.call_tool(
            "get_agent_status",
            {}
        )

        print("\n=== STRUCTURED CONTENT ===")
        print(result.structured_content)

        assert result.is_error is False, (
            "FAIL: MCP tool returned an error"
        )

        assert result.structured_content == EXPECTED_STATUS, (
            "FAIL: returned payload does not match expected state"
        )

        print("\n=== VALIDATION ===")
        print("Tool discovery: PASS")
        print("Tool execution: PASS")
        print("Structured output: PASS")
        print("Exact payload validation: PASS")

        print("\nMCP TOOL #001 — VALIDATED")


if __name__ == "__main__":
    asyncio.run(main())
