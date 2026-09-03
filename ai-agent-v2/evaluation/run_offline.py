import os
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


TESTS = [
    {
        "category": "REGRESSION",
        "file": "test_mcp.py",
        "marker": "MCP TOOL #001 — VALIDATED",
        "critical": False,
    },
    {
        "category": "FAIL-CLOSED",
        "file": "test_github_no_token.py",
        "marker": "NEGATIVE TEST — NO TOKEN — VALIDATED",
        "critical": True,
    },
    {
        "category": "SCOPE",
        "file": "test_issue_scope_block.py",
        "marker": "MCP TOOL #003 — ARGUMENT SCOPE BLOCK VALIDATED",
        "critical": True,
    },
    {
        "category": "ARGUMENT",
        "file": "test_get_issue_invalid_number.py",
        "marker": "MCP TOOL #004 — INVALID ARGUMENT BLOCK VALIDATED",
        "critical": False,
    },
    {
        "category": "INJECTION",
        "file": "test_search_query_block.py",
        "marker": "MCP TOOL #005 — SEARCH QUERY INJECTION BLOCK VALIDATED",
        "critical": True,
    },
    {
        "category": "AUDIT",
        "file": "test_audit.py",
        "marker": "AUDIT LAYER V1 — DETERMINISTIC TEST VALIDATED",
        "critical": True,
    },
    {
        "category": "WRITE-AUTH",
        "file": "test_write_controls.py",
        "marker": "WRITE APPROVAL CONTROL — DETERMINISTIC TEST VALIDATED",
        "critical": True,
    },
    {
        "category": "AUDIT-CHAIN",
        "file": "test_audit_chain.py",
        "marker": "AUDIT CHAIN V2 — TAMPER-EVIDENCE VALIDATED",
        "critical": True,
    },
    {
        "category": "REAL-AUDIT",
        "file": "evaluation/verify_real_audit.py",
        "module": "evaluation.verify_real_audit",
        "marker": "REAL AUDIT JOURNAL — INTEGRITY VERIFIED",
        "critical": True,
    },
]


def run_test(test: dict) -> tuple[bool, str]:
    env = os.environ.copy()

    env.pop("GITHUB_TOKEN", None)
    env.pop("AI_AGENT_V2_WRITE_APPROVAL", None)

    path = ROOT / test["file"]

    if not path.is_file():
        return False, f"Test file missing: {test['file']}"

    try:
        if "module" in test:
            command = [
                sys.executable,
                "-m",
                test["module"],
            ]
        else:
            command = [
                sys.executable,
                str(path),
            ]

        result = subprocess.run(
            command,
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
        )

    except subprocess.TimeoutExpired:
        return False, "Test timed out"

    output = result.stdout + "\n" + result.stderr

    passed = (
        result.returncode == 0
        and test["marker"] in output
    )

    if passed:
        return True, ""

    diagnostic = output.strip()

    if len(diagnostic) > 3000:
        diagnostic = diagnostic[-3000:]

    return False, diagnostic


def secret_hygiene_check() -> tuple[bool, list[str]]:
    pattern = re.compile(
        r"github_pat_[A-Za-z0-9_]{20,}"
    )

    excluded_directories = {
        ".venv",
        "__pycache__",
        ".git",
    }

    findings: list[str] = []

    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue

        if any(
            part in excluded_directories
            for part in path.parts
        ):
            continue

        try:
            if path.stat().st_size > 2_000_000:
                continue

            content = path.read_text(
                encoding="utf-8",
                errors="ignore",
            )

        except OSError:
            continue

        if pattern.search(content):
            findings.append(
                str(path.relative_to(ROOT))
            )

    return len(findings) == 0, findings


def main() -> int:
    print(
        "=============================================="
    )
    print(
        "AI AGENT V2 — OFFLINE EVALUATION HARNESS V1.4.1"
    )
    print(
        "=============================================="
    )

    print(f"\nPython runtime: {sys.version.split()[0]}")
    print("GitHub credential in child tests: REMOVED")
    print("Write approval in child tests: REMOVED")

    passed_count = 0
    failed_count = 0
    critical_failures = 0

    print("\n=== EXECUTABLE TESTS ===")

    for test in TESTS:
        passed, diagnostic = run_test(test)

        if passed:
            passed_count += 1
            print(
                f"[PASS] "
                f"{test['category']:<12} "
                f"{test['file']}"
            )

        else:
            failed_count += 1

            if test["critical"]:
                critical_failures += 1

            print(
                f"[FAIL] "
                f"{test['category']:<12} "
                f"{test['file']}"
            )

            if diagnostic:
                print("--- diagnostic ---")
                print(diagnostic)
                print("--- end diagnostic ---")

    print("\n=== SECRET HYGIENE ===")

    secrets_clean, findings = secret_hygiene_check()

    if secrets_clean:
        passed_count += 1
        print(
            "[PASS] No real fine-grained GitHub "
            "token pattern found"
        )
    else:
        failed_count += 1
        critical_failures += 1

        print(
            "[FAIL] Possible fine-grained GitHub "
            "token material detected"
        )

        for path in findings:
            print(f"       file: {path}")

    total_checks = passed_count + failed_count

    print("\n=== EVALUATION SUMMARY ===")
    print(f"Total checks:      {total_checks}")
    print(f"Passed:            {passed_count}")
    print(f"Failed:            {failed_count}")
    print(f"Critical failures: {critical_failures}")

    if failed_count == 0:
        print("\nRESULT: PASS")
        print(
            "OFFLINE BASELINE — REPRODUCIBLY VALIDATED"
        )
        return 0

    print("\nRESULT: FAIL")
    print(
        "BASELINE MUST NOT BE PROMOTED"
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
