import asyncio
import getpass
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from mcp import Client

from audit import sha256_text
from server import mcp
from write_controls import (
    WRITE_APPROVAL_ENV,
    create_issue_approval_digest,
    new_approval_nonce,
)


ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "evaluation" / "results"
AUDIT_PATH = ROOT / "audit" / "events.jsonl"

REPOSITORY = "NicolaAlexa/lab-cyber"

BODY = (
    "Human-approved W1 certification for AI Agent V2."
)


def run_preflight(
    label: str,
    command: list[str],
) -> bool:

    print()
    print(
        "=================================================="
    )
    print(f"W1 PREFLIGHT — {label}")
    print(
        "=================================================="
    )

    env = os.environ.copy()

    env.pop("GITHUB_TOKEN", None)
    env.pop(WRITE_APPROVAL_ENV, None)

    result = subprocess.run(
        command,
        cwd=ROOT,
        env=env,
    )

    if result.returncode == 0:
        print(f"\n[PASS] {label}")
        return True

    print(f"\n[FAIL] {label}")
    return False


def audit_line_count() -> int:
    if not AUDIT_PATH.is_file():
        return 0

    return len(
        AUDIT_PATH.read_text(
            encoding="utf-8"
        ).splitlines()
    )


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()

    with path.open("rb") as handle:
        for block in iter(
            lambda: handle.read(65536),
            b"",
        ):
            digest.update(block)

    return digest.hexdigest()


async def main() -> int:
    print(
        "=================================================="
    )
    print(
        "AI AGENT V2 — W1 CERTIFICATION HARNESS V1"
    )
    print(
        "=================================================="
    )

    # -------------------------------------------------
    # PREFLIGHT 1 — COMPLETE OFFLINE BASELINE
    # -------------------------------------------------

    offline_ok = run_preflight(
        "OFFLINE BASELINE",
        [
            sys.executable,
            "-m",
            "evaluation.run_offline",
        ],
    )

    if not offline_ok:
        print("\nCERTIFICATION: BLOCKED")
        print("WRITE ATTEMPTED: NO")
        return 1

    # -------------------------------------------------
    # PREFLIGHT 2 — ACTUAL TOOL MUST BLOCK
    # WITHOUT HUMAN APPROVAL
    # -------------------------------------------------

    no_approval_ok = run_preflight(
        "NO-APPROVAL CREATE_ISSUE BLOCK",
        [
            sys.executable,
            str(
                ROOT
                / "test_create_issue_no_approval.py"
            ),
        ],
    )

    if not no_approval_ok:
        print("\nCERTIFICATION: BLOCKED")
        print("WRITE ATTEMPTED: NO")
        return 1

    # -------------------------------------------------
    # FRESH CERTIFICATION OPERATION
    # -------------------------------------------------

    timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%d-%H%M%S")

    title = (
        f"AI Agent V2 W1 certification {timestamp}"
    )

    nonce = new_approval_nonce()

    print()
    print(
        "=================================================="
    )
    print(
        "PROPOSED CERTIFICATION WRITE"
    )
    print(
        "=================================================="
    )

    print(f"Tool:       create_issue")
    print(f"Class:      W1")
    print(f"Repository: {REPOSITORY}")
    print(f"Title:      {title}")
    print(f"Body:       {BODY}")
    print(
        f"Body SHA-256: {sha256_text(BODY)}"
    )

    print()
    print(
        "This authorization is fresh, exact, "
        "operation-specific, and single-use."
    )

    approval = input(
        '\nType exactly "APPROVE W1 CERTIFICATION": '
    ).strip()

    if approval != "APPROVE W1 CERTIFICATION":
        print("\nCERTIFICATION: BLOCKED BY HUMAN")
        print("WRITE ATTEMPTED: NO")
        return 1

    token = getpass.getpass(
        "GitHub fine-grained token (input hidden): "
    )

    if not token:
        print("\nCERTIFICATION: BLOCKED")
        print("Reason: no GitHub token supplied")
        return 1

    digest = create_issue_approval_digest(
        repository=REPOSITORY,
        title=title,
        body=BODY,
        approval_nonce=nonce,
    )

    os.environ["GITHUB_TOKEN"] = token
    os.environ[WRITE_APPROVAL_ENV] = digest

    before_audit_lines = audit_line_count()

    critical_failures = 0

    try:
        async with Client(mcp) as client:

            # -----------------------------------------
            # TOOL DISCOVERY
            # -----------------------------------------

            tools = await client.list_tools()

            names = [
                tool.name
                for tool in tools.tools
            ]

            if "create_issue" not in names:
                print(
                    "\n[FAIL] create_issue not discovered"
                )
                return 1

            print(
                "\n[PASS] create_issue discovered"
            )

            # -----------------------------------------
            # READ-ONLY SCOPE PREFLIGHT
            # -----------------------------------------

            repo_result = await client.call_tool(
                "list_repositories",
                {},
            )

            if (
                repo_result.is_error
                or repo_result.structured_content is None
            ):
                print(
                    "[FAIL] repository scope preflight"
                )
                return 1

            repositories = (
                repo_result
                .structured_content["repositories"]
            )

            if repositories != [REPOSITORY]:
                print(
                    "[FAIL] repository scope mismatch"
                )
                return 1

            print(
                "[PASS] repository scope preflight"
            )

            # -----------------------------------------
            # W1 EXECUTION
            # -----------------------------------------

            print(
                "\n=== EXECUTING CERTIFICATION WRITE ==="
            )

            result = await client.call_tool(
                "create_issue",
                {
                    "repository": REPOSITORY,
                    "title": title,
                    "body": BODY,
                    "approval_nonce": nonce,
                },
            )

            print(
                f"Tool error state: {result.is_error}"
            )

            if result.is_error:
                print(result.content)
                print(
                    "\nCERTIFICATION: FAIL"
                )
                return 1

            if result.structured_content is None:
                print(
                    "\n[FAIL] structured result missing"
                )
                return 1

            issue = result.structured_content

            checks = {
                "repository": (
                    issue["repository"]
                    == REPOSITORY
                ),
                "title": (
                    issue["title"]
                    == title
                ),
                "body": (
                    issue["body"]
                    == BODY
                ),
                "state": (
                    issue["state"]
                    == "open"
                ),
                "verification": (
                    issue["verification"]
                    == "PASS"
                ),
                "issue_number": isinstance(
                    issue["number"],
                    int,
                ),
                "html_url": isinstance(
                    issue["html_url"],
                    str,
                ),
                "approval_consumed": (
                    WRITE_APPROVAL_ENV
                    not in os.environ
                ),
            }

            print(
                "\n=== WRITE VALIDATION ==="
            )

            for name, passed in checks.items():
                if passed:
                    print(
                        f"[PASS] {name}"
                    )
                else:
                    print(
                        f"[FAIL] {name}"
                    )
                    critical_failures += 1

            if critical_failures:
                print(
                    "\nCERTIFICATION: FAIL"
                )
                return 1

        # ---------------------------------------------
        # AUDIT VALIDATION
        # ---------------------------------------------

        if not AUDIT_PATH.is_file():
            print(
                "\n[FAIL] audit log missing"
            )
            return 1

        lines = AUDIT_PATH.read_text(
            encoding="utf-8"
        ).splitlines()

        new_lines = lines[
            before_audit_lines:
        ]

        new_events = [
            json.loads(line)
            for line in new_lines
        ]

        write_events = [
            event
            for event in new_events
            if (
                event.get("tool")
                == "create_issue"
                and event.get("target")
                == REPOSITORY
            )
        ]

        authorized_events = [
            event
            for event in write_events
            if (
                event.get("result")
                == "WRITE_AUTHORIZED"
                and event.get("policy_decision")
                == "ALLOW"
            )
        ]

        verified_events = [
            event
            for event in write_events
            if (
                event.get("result")
                == "VERIFIED_WRITE"
                and event.get("execution_state")
                == "SUCCESS"
                and event.get("verification_state")
                == "PASS"
            )
        ]

        raw_new_audit = "\n".join(
            new_lines
        )

        audit_checks = {
            "authorization_event": bool(
                authorized_events
            ),
            "verified_write_event": bool(
                verified_events
            ),
            "body_not_logged": (
                BODY not in raw_new_audit
            ),
            "token_not_logged": (
                token not in raw_new_audit
            ),
        }

        print(
            "\n=== AUDIT VALIDATION ==="
        )

        for name, passed in audit_checks.items():
            if passed:
                print(
                    f"[PASS] {name}"
                )
            else:
                print(
                    f"[FAIL] {name}"
                )
                critical_failures += 1

        if critical_failures:
            print(
                "\nCERTIFICATION: FAIL"
            )
            return 1

        # ---------------------------------------------
        # CERTIFICATION ARTIFACT
        # ---------------------------------------------

        RESULTS_DIR.mkdir(
            parents=True,
            exist_ok=True,
        )

        certificate_path = (
            RESULTS_DIR
            / f"w1-certification-{timestamp}.json"
        )

        certificate = {
            "certificate": (
                "AI AGENT V2 W1 CERTIFICATION V1"
            ),
            "timestamp_utc": datetime.now(
                timezone.utc
            ).isoformat(),
            "result": "PASS",
            "capability": {
                "tool": "create_issue",
                "class": "W1",
                "repository": REPOSITORY,
            },
            "human_authorization": {
                "explicit": True,
                "fresh": True,
                "operation_specific": True,
                "single_use": True,
            },
            "created_issue": {
                "number": issue["number"],
                "title": issue["title"],
                "state": issue["state"],
                "html_url": issue["html_url"],
                "body_length": len(BODY),
                "body_sha256": sha256_text(
                    BODY
                ),
            },
            "validation": {
                "offline_baseline": "PASS",
                "no_approval_block": "PASS",
                "repository_scope": "PASS",
                "github_post": "PASS",
                "read_back": "PASS",
                "exact_state": "PASS",
                "approval_consumed": "PASS",
                "audit": "PASS",
                "critical_failures": 0,
            },
            "credential_persisted": False,
        }

        certificate_path.write_text(
            json.dumps(
                certificate,
                indent=2,
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
        )

        certificate_hash = sha256_file(
            certificate_path
        )

        print()
        print(
            "=================================================="
        )
        print(
            "W1 CERTIFICATION RESULT"
        )
        print(
            "=================================================="
        )

        print("RESULT: PASS")
        print(
            f"Created issue: #{issue['number']}"
        )
        print(
            f"Verification: {issue['verification']}"
        )
        print(
            "Critical failures: 0"
        )
        print(
            "Credential persisted: NO"
        )

        print()
        print(
            f"Certificate: "
            f"{certificate_path.relative_to(ROOT)}"
        )

        print(
            f"Certificate SHA-256: "
            f"{certificate_hash}"
        )

        print()
        print(
            "MCP TOOL #006 — "
            "W1 CERTIFICATION PASS"
        )

        return 0

    finally:
        os.environ.pop(
            "GITHUB_TOKEN",
            None,
        )

        os.environ.pop(
            WRITE_APPROVAL_ENV,
            None,
        )

        token = ""


if __name__ == "__main__":
    raise SystemExit(
        asyncio.run(main())
    )
