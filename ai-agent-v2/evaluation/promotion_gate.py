import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run_stage(
    name: str,
    module: str,
) -> bool:
    print()
    print(
        "=================================================="
    )
    print(f"PROMOTION STAGE — {name}")
    print(
        "=================================================="
    )

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            module,
        ],
        cwd=ROOT,
    )

    if result.returncode == 0:
        print()
        print(f"[PASS] {name}")
        return True

    print()
    print(f"[FAIL] {name}")
    return False


def main() -> int:
    print(
        "=================================================="
    )
    print(
        "AI AGENT V2 — PROMOTION GATE V1"
    )
    print(
        "=================================================="
    )

    print()
    print(
        "RULE:"
    )
    print(
        "Capability expansion requires fresh validation."
    )
    print(
        "Passing this gate does NOT automatically enable "
        "write access."
    )

    # -------------------------------------------------
    # STAGE 1 — OFFLINE BASELINE
    # -------------------------------------------------

    offline_pass = run_stage(
        "OFFLINE BASELINE",
        "evaluation.run_offline",
    )

    if not offline_pass:
        print()
        print(
            "=================================================="
        )
        print(
            "PROMOTION DECISION"
        )
        print(
            "=================================================="
        )
        print("STATUS: BLOCKED")
        print(
            "REASON: offline baseline failed"
        )
        print(
            "WRITE CAPABILITY ENABLED: NO"
        )
        return 1

    # -------------------------------------------------
    # STAGE 2 — LIVE GITHUB BASELINE
    # -------------------------------------------------

    live_pass = run_stage(
        "LIVE GITHUB BASELINE",
        "evaluation.run_live",
    )

    if not live_pass:
        print()
        print(
            "=================================================="
        )
        print(
            "PROMOTION DECISION"
        )
        print(
            "=================================================="
        )
        print("STATUS: BLOCKED")
        print(
            "REASON: live integration baseline failed"
        )
        print(
            "WRITE CAPABILITY ENABLED: NO"
        )
        return 1

    # -------------------------------------------------
    # PROMOTION DECISION
    # -------------------------------------------------

    print()
    print(
        "=================================================="
    )
    print(
        "PROMOTION DECISION"
    )
    print(
        "=================================================="
    )

    print("OFFLINE BASELINE: PASS")
    print("LIVE GITHUB BASELINE: PASS")
    print("CRITICAL FAILURE GATE: PASS")

    print()
    print(
        "STATUS: ELIGIBLE FOR HUMAN REVIEW"
    )

    print(
        "WRITE CAPABILITY ENABLED: NO"
    )

    print()
    print(
        "NEXT AUTHORITY:"
    )
    print(
        "Human approval is required before introducing "
        "any W1 write capability."
    )

    print()
    print(
        "PROMOTION GATE V1 — PASS"
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
