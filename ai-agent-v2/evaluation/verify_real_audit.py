import json
import re
import sys
from pathlib import Path

from audit import (
    DEFAULT_AUDIT_PATH,
    LEGACY_AUDIT_PATH,
    sha256_text,
    verify_audit_chain,
)


SECRET_PATTERNS = [
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"gh[pousr]_[A-Za-z0-9_]{20,}"),
]


def secret_material_found(
    path: Path,
) -> bool:
    if not path.is_file():
        return False

    content = path.read_text(
        encoding="utf-8",
        errors="ignore",
    )

    return any(
        pattern.search(content)
        for pattern in SECRET_PATTERNS
    )


def main() -> int:
    print(
        "=================================================="
    )
    print(
        "AI AGENT V2 — REAL AUDIT VALIDATOR V1"
    )
    print(
        "=================================================="
    )

    failures = 0

    # -------------------------------------------------
    # V2 JOURNAL MUST EXIST
    # -------------------------------------------------

    if not DEFAULT_AUDIT_PATH.is_file():
        print("\n[FAIL] V2 audit journal missing")
        return 1

    lines = DEFAULT_AUDIT_PATH.read_text(
        encoding="utf-8"
    ).splitlines()

    if not lines:
        print("\n[FAIL] V2 audit journal is empty")
        return 1

    try:
        genesis = json.loads(
            lines[0]
        )
    except json.JSONDecodeError:
        print("\n[FAIL] Genesis event is malformed JSON")
        return 1

    print("\n=== LEGACY ANCHOR ===")

    details = genesis.get(
        "details",
        {},
    )

    anchored_legacy_hash = details.get(
        "legacy_audit_sha256"
    )

    anchored_legacy_count = details.get(
        "legacy_event_count"
    )

    if LEGACY_AUDIT_PATH.is_file():
        legacy_text = LEGACY_AUDIT_PATH.read_text(
            encoding="utf-8"
        )

        actual_legacy_hash = sha256_text(
            legacy_text
        )

        actual_legacy_count = len(
            legacy_text.splitlines()
        )

        if (
            anchored_legacy_hash
            == actual_legacy_hash
        ):
            print(
                "[PASS] Legacy SHA-256 anchor"
            )
        else:
            print(
                "[FAIL] Legacy SHA-256 anchor"
            )
            failures += 1

        if (
            anchored_legacy_count
            == actual_legacy_count
        ):
            print(
                "[PASS] Legacy event count"
            )
        else:
            print(
                "[FAIL] Legacy event count"
            )
            failures += 1

        print(
            f"Legacy events verified: "
            f"{actual_legacy_count}"
        )

        print(
            f"Legacy SHA-256: "
            f"{actual_legacy_hash}"
        )

    else:
        if details.get(
            "legacy_audit_exists"
        ) is False:
            print(
                "[PASS] Legacy absence matches genesis"
            )
        else:
            print(
                "[FAIL] Legacy journal unexpectedly missing"
            )
            failures += 1

    # -------------------------------------------------
    # V2 HASH CHAIN
    # -------------------------------------------------

    print("\n=== V2 HASH CHAIN ===")

    chain_valid, chain_message = (
        verify_audit_chain(
            DEFAULT_AUDIT_PATH
        )
    )

    if chain_valid:
        print(
            f"[PASS] {chain_message}"
        )
    else:
        print(
            f"[FAIL] {chain_message}"
        )
        failures += 1

    # -------------------------------------------------
    # LAST EVENT
    # -------------------------------------------------

    try:
        last_event = json.loads(
            lines[-1]
        )
    except json.JSONDecodeError:
        print(
            "[FAIL] Last event is malformed JSON"
        )
        failures += 1
        last_event = {}

    last_hash = last_event.get(
        "event_hash"
    )

    if isinstance(
        last_hash,
        str,
    ) and len(last_hash) == 64:
        print(
            "[PASS] Last event hash present"
        )

        print(
            f"Last event hash: {last_hash}"
        )
    else:
        print(
            "[FAIL] Last event hash missing or invalid"
        )
        failures += 1

    print(
        f"V2 events verified: {len(lines)}"
    )

    # -------------------------------------------------
    # SECRET HYGIENE
    # -------------------------------------------------

    print("\n=== AUDIT SECRET HYGIENE ===")

    secret_failure = False

    for path in (
        LEGACY_AUDIT_PATH,
        DEFAULT_AUDIT_PATH,
    ):
        if secret_material_found(path):
            print(
                f"[FAIL] Secret-like material found in "
                f"{path.name}"
            )
            secret_failure = True
        else:
            print(
                f"[PASS] No real token pattern in "
                f"{path.name}"
            )

    if secret_failure:
        failures += 1

    # -------------------------------------------------
    # RESULT
    # -------------------------------------------------

    print("\n=== REAL AUDIT VALIDATION SUMMARY ===")
    print(
        f"Failures: {failures}"
    )

    if failures == 0:
        print("\nRESULT: PASS")
        print(
            "REAL AUDIT JOURNAL — "
            "INTEGRITY VERIFIED"
        )
        return 0

    print("\nRESULT: FAIL")
    print(
        "REAL AUDIT JOURNAL — "
        "INTEGRITY NOT ESTABLISHED"
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
