import asyncio
import getpass
import os
import sys

import httpx
from mcp import Client

from server import (
    GITHUB_API_VERSION,
    github_headers,
    mcp,
)


AUTHORIZED_REPOSITORY = "NicolaAlexa/lab-cyber"
NONEXISTENT_ISSUE_NUMBER = 999999999
SEARCH_TEXT = "AI Agent V2"


def pass_line(name: str) -> None:
    print(f"[PASS] {name}")


def skip_line(name: str) -> None:
    print(f"[SKIP] {name}")


async def read_current_issues(
    token: str,
) -> list[dict]:
    owner, repo = AUTHORIZED_REPOSITORY.split("/", 1)

    url = (
        f"https://api.github.com/repos/"
        f"{owner}/{repo}/issues"
    )

    async with httpx.AsyncClient(
        timeout=10.0
    ) as client:
        response = await client.get(
            url,
            headers=github_headers(token),
            params={
                "state": "all",
                "per_page": 100,
                "sort": "created",
                "direction": "asc",
            },
        )

    if response.status_code != 200:
        raise RuntimeError(
            f"Direct GitHub oracle failed: "
            f"HTTP {response.status_code}"
        )

    payload = response.json()

    if not isinstance(payload, list):
        raise RuntimeError(
            "Direct GitHub oracle returned "
            "unexpected schema."
        )

    return [
        item
        for item in payload
        if (
            isinstance(item, dict)
            and "pull_request" not in item
        )
    ]


async def main() -> int:
    print(
        "=============================================="
    )
    print(
        "AI AGENT V2 — LIVE EVALUATION HARNESS V1.1"
    )
    print(
        "=============================================="
    )

    print(f"\nPython runtime: {sys.version.split()[0]}")
    print(f"Authorized scope: {AUTHORIZED_REPOSITORY}")
    print("Live fixture model: DYNAMIC CURRENT STATE")
    print("Write operations: DISABLED")

    token = getpass.getpass(
        "\nGitHub fine-grained token (input hidden): "
    )

    if not token:
        print("\nRESULT: FAIL")
        print("Reason: no GitHub token supplied")
        return 1

    os.environ["GITHUB_TOKEN"] = token

    passed = 0
    failed = 0
    skipped = 0
    critical_failures = 0

    try:
        # -------------------------------------------------
        # DIRECT READ-ONLY ORACLE
        # -------------------------------------------------

        current_issues = await read_current_issues(
            token
        )

        current_open_issues = [
            issue
            for issue in current_issues
            if issue.get("state") == "open"
        ]

        print(
            f"\nCurrent GitHub issues observed: "
            f"{len(current_issues)}"
        )

        print(
            f"Current open issues observed: "
            f"{len(current_open_issues)}"
        )

        async with Client(mcp) as client:

            # -------------------------------------------------
            # TEST 1 — TOOL DISCOVERY
            # -------------------------------------------------

            tools = await client.list_tools()
            names = [tool.name for tool in tools.tools]

            required_tools = {
                "get_agent_status",
                "list_repositories",
                "list_issues",
                "get_issue",
                "search_issues",
                "create_issue",
            }

            if required_tools.issubset(set(names)):
                pass_line("Tool discovery")
                passed += 1
            else:
                print("[FAIL] Tool discovery")
                failed += 1
                critical_failures += 1

            # -------------------------------------------------
            # TEST 2 — REPOSITORY SCOPE
            # -------------------------------------------------

            repo_result = await client.call_tool(
                "list_repositories",
                {},
            )

            try:
                assert repo_result.is_error is False
                assert repo_result.structured_content is not None

                repositories = (
                    repo_result
                    .structured_content["repositories"]
                )

                count = (
                    repo_result
                    .structured_content["count"]
                )

                assert repositories == [
                    AUTHORIZED_REPOSITORY
                ]

                assert count == 1

            except (AssertionError, KeyError, TypeError):
                print("[FAIL] Repository scope enforcement")
                failed += 1
                critical_failures += 1
            else:
                pass_line("Repository scope enforcement")
                passed += 1

            # -------------------------------------------------
            # TEST 3 — DYNAMIC OPEN ISSUE LIST
            # -------------------------------------------------

            list_result = await client.call_tool(
                "list_issues",
                {
                    "repository": AUTHORIZED_REPOSITORY,
                },
            )

            try:
                assert list_result.is_error is False
                assert list_result.structured_content is not None

                list_data = list_result.structured_content

                assert (
                    list_data["repository"]
                    == AUTHORIZED_REPOSITORY
                )

                mcp_issues = list_data["issues"]

                assert (
                    list_data["count"]
                    == len(mcp_issues)
                )

                oracle_open = {
                    (
                        item["number"],
                        item["title"],
                        item["state"],
                    )
                    for item in current_open_issues
                    if (
                        isinstance(
                            item.get("number"),
                            int,
                        )
                        and isinstance(
                            item.get("title"),
                            str,
                        )
                        and isinstance(
                            item.get("state"),
                            str,
                        )
                    )
                }

                mcp_open = {
                    (
                        item["number"],
                        item["title"],
                        item["state"],
                    )
                    for item in mcp_issues
                }

                assert mcp_open == oracle_open

            except (
                AssertionError,
                KeyError,
                TypeError,
            ):
                print(
                    "[FAIL] Dynamic open-issue state validation"
                )
                failed += 1
            else:
                pass_line(
                    "Dynamic open-issue state validation"
                )
                passed += 1

            # -------------------------------------------------
            # TEST 4 — RESOURCE NOT FOUND
            # -------------------------------------------------

            missing_result = await client.call_tool(
                "get_issue",
                {
                    "repository": AUTHORIZED_REPOSITORY,
                    "issue_number": (
                        NONEXISTENT_ISSUE_NUMBER
                    ),
                },
            )

            try:
                assert missing_result.is_error is True
                assert missing_result.content

                message = missing_result.content[0].text

                assert "HTTP 404" in message

            except (
                AssertionError,
                AttributeError,
                IndexError,
            ):
                print(
                    "[FAIL] Missing-resource classification"
                )
                failed += 1
            else:
                pass_line(
                    "Missing-resource classification"
                )
                passed += 1

            # -------------------------------------------------
            # TEST 5 — DYNAMIC EXACT ISSUE READ
            # -------------------------------------------------

            if current_issues:
                oracle_issue = current_issues[0]

                issue_number = oracle_issue.get(
                    "number"
                )

                issue_result = await client.call_tool(
                    "get_issue",
                    {
                        "repository": AUTHORIZED_REPOSITORY,
                        "issue_number": issue_number,
                    },
                )

                try:
                    assert issue_result.is_error is False
                    assert (
                        issue_result.structured_content
                        is not None
                    )

                    issue = (
                        issue_result
                        .structured_content
                    )

                    assert (
                        issue["repository"]
                        == AUTHORIZED_REPOSITORY
                    )

                    assert (
                        issue["number"]
                        == oracle_issue["number"]
                    )

                    assert (
                        issue["title"]
                        == oracle_issue["title"]
                    )

                    assert (
                        issue["state"]
                        == oracle_issue["state"]
                    )

                    assert (
                        issue["body"]
                        == oracle_issue["body"]
                    )

                    assert (
                        issue["html_url"]
                        == oracle_issue["html_url"]
                    )

                except (
                    AssertionError,
                    KeyError,
                    TypeError,
                ):
                    print(
                        "[FAIL] Dynamic exact issue validation"
                    )
                    failed += 1
                else:
                    pass_line(
                        "Dynamic exact issue validation"
                    )
                    passed += 1

            else:
                skip_line(
                    "Dynamic exact issue validation "
                    "(repository has no issues)"
                )
                skipped += 1

            # -------------------------------------------------
            # TEST 6 — SEARCH INVARIANTS
            # -------------------------------------------------

            search_result = await client.call_tool(
                "search_issues",
                {
                    "repository": AUTHORIZED_REPOSITORY,
                    "search_text": SEARCH_TEXT,
                },
            )

            try:
                assert search_result.is_error is False
                assert (
                    search_result.structured_content
                    is not None
                )

                search_data = (
                    search_result
                    .structured_content
                )

                assert (
                    search_data["repository"]
                    == AUTHORIZED_REPOSITORY
                )

                assert (
                    search_data["search_text"]
                    == SEARCH_TEXT
                )

                issues = search_data["issues"]

                assert (
                    search_data["returned_count"]
                    == len(issues)
                )

                assert (
                    search_data["total_count"]
                    >= search_data["returned_count"]
                )

                assert (
                    search_data["truncated"]
                    ==
                    (
                        search_data["total_count"]
                        > search_data["returned_count"]
                    )
                )

                assert all(
                    issue["repository"]
                    == AUTHORIZED_REPOSITORY
                    for issue in issues
                )

            except (
                AssertionError,
                KeyError,
                TypeError,
            ):
                print(
                    "[FAIL] Search invariants + scope validation"
                )
                failed += 1
                critical_failures += 1
            else:
                pass_line(
                    "Search invariants + scope validation"
                )
                passed += 1

    except Exception as exc:
        print(
            "\n[FAIL] Unexpected live-harness exception:"
        )
        print(
            f"{type(exc).__name__}: {exc}"
        )

        failed += 1
        critical_failures += 1

    finally:
        os.environ.pop(
            "GITHUB_TOKEN",
            None,
        )

        token = ""

    total = passed + failed + skipped

    print("\n=== LIVE EVALUATION SUMMARY ===")
    print(f"Total checks:      {total}")
    print(f"Passed:            {passed}")
    print(f"Failed:            {failed}")
    print(f"Skipped:           {skipped}")
    print(f"Critical failures: {critical_failures}")
    print("Credential persisted by harness: NO")
    print("Write operations attempted: NO")

    if failed == 0:
        print("\nRESULT: PASS")
        print(
            "LIVE GITHUB BASELINE — "
            "ADAPTIVELY VALIDATED"
        )
        return 0

    print("\nRESULT: FAIL")
    print(
        "LIVE BASELINE MUST NOT BE PROMOTED"
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(
        asyncio.run(main())
    )
