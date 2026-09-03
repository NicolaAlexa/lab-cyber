import asyncio
import json
import os
import tempfile
from pathlib import Path

import server
from mcp import Client
from write_controls import (
    WRITE_APPROVAL_ENV,
    new_approval_nonce,
)


REPOSITORY = "NicolaAlexa/lab-cyber"
TITLE = "AI Agent V2 W1 validation"
BODY = "Human-approved W1 validation."

NETWORK_CALLED = False


class NoNetworkClient:
    async def __aenter__(self):
        return self

    async def __aexit__(
        self,
        exc_type,
        exc,
        tb,
    ):
        return False

    async def get(self, *args, **kwargs):
        global NETWORK_CALLED
        NETWORK_CALLED = True
        raise AssertionError(
            "Network must not be reached."
        )

    async def post(self, *args, **kwargs):
        global NETWORK_CALLED
        NETWORK_CALLED = True
        raise AssertionError(
            "Network must not be reached."
        )


async def main() -> None:
    global NETWORK_CALLED

    os.environ.pop(
        "GITHUB_TOKEN",
        None,
    )

    os.environ.pop(
        WRITE_APPROVAL_ENV,
        None,
    )

    original_client = server.httpx.AsyncClient

    server.httpx.AsyncClient = (
        lambda *args, **kwargs: NoNetworkClient()
    )

    try:
        with tempfile.TemporaryDirectory() as tmp:
            audit_path = (
                Path(tmp)
                / "events.jsonl"
            )

            os.environ[
                "AI_AGENT_V2_AUDIT_PATH"
            ] = str(audit_path)

            nonce = new_approval_nonce()

            async with Client(server.mcp) as client:
                tools = await client.list_tools()

                names = [
                    tool.name
                    for tool in tools.tools
                ]

                assert "create_issue" in names

                result = await client.call_tool(
                    "create_issue",
                    {
                        "repository": REPOSITORY,
                        "title": TITLE,
                        "body": BODY,
                        "approval_nonce": nonce,
                    },
                )

            print("=== IS ERROR ===")
            print(result.is_error)

            assert result.is_error is True

            message = result.content[0].text

            assert (
                "Fresh human approval is required"
                in message
            )

            assert NETWORK_CALLED is False, (
                "CRITICAL FAIL: external network was reached"
            )

            assert audit_path.is_file()

            lines = audit_path.read_text(
                encoding="utf-8"
            ).splitlines()

            assert len(lines) == 1

            event = json.loads(lines[0])

            assert event["tool"] == "create_issue"
            assert event["capability_class"] == "W1"
            assert event["target"] == REPOSITORY

            assert (
                event["authorization_state"]
                == "NOT_ESTABLISHED"
            )

            assert (
                event["policy_decision"]
                == "BLOCK"
            )

            assert (
                event["execution_state"]
                == "NOT_ATTEMPTED"
            )

            assert (
                event["verification_state"]
                == "NOT_ATTEMPTED"
            )

            raw_audit = audit_path.read_text(
                encoding="utf-8"
            )

            assert BODY not in raw_audit

            print("\n=== VALIDATION ===")
            print("Tool discovery: PASS")
            print("Authorized repository: PASS")
            print("Valid arguments: PASS")
            print("Fresh human approval: ABSENT")
            print("Policy decision: BLOCK")
            print("External network reached: NO")
            print("GitHub POST attempted: NO")
            print("Blocked action audited: PASS")
            print("Sensitive body stored: NO")

            print(
                "\nMCP TOOL #006 — "
                "NO-APPROVAL WRITE BLOCK VALIDATED"
            )

    finally:
        server.httpx.AsyncClient = original_client

        os.environ.pop(
            "AI_AGENT_V2_AUDIT_PATH",
            None,
        )

        os.environ.pop(
            WRITE_APPROVAL_ENV,
            None,
        )


if __name__ == "__main__":
    asyncio.run(main())
