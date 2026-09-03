import json
import tempfile
from pathlib import Path

from audit import (
    GENESIS_HASH,
    verify_audit_chain,
    write_audit_event,
)


def add_event(
    path: Path,
    result: str,
) -> None:
    write_audit_event(
        mode="PROJECT",
        objective="Audit-chain validation",
        tool="create_issue",
        capability_class="W1",
        target="NicolaAlexa/lab-cyber",
        authorization_state="EXPLICIT",
        policy_decision="ALLOW",
        execution_state="SUCCESS",
        verification_state="PASS",
        error_class=None,
        result=result,
        details={
            "fixture": True,
        },
        audit_path=path,
    )


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "events-v2.jsonl"

        # -------------------------------------------------
        # BUILD CLEAN CHAIN
        # -------------------------------------------------

        add_event(path, "EVENT_1")
        add_event(path, "EVENT_2")
        add_event(path, "EVENT_3")

        lines = path.read_text(
            encoding="utf-8"
        ).splitlines()

        assert len(lines) == 3

        events = [
            json.loads(line)
            for line in lines
        ]

        assert (
            events[0]["previous_hash"]
            == GENESIS_HASH
        )

        assert (
            events[1]["previous_hash"]
            == events[0]["event_hash"]
        )

        assert (
            events[2]["previous_hash"]
            == events[1]["event_hash"]
        )

        clean_ok, clean_message = (
            verify_audit_chain(path)
        )

        assert clean_ok is True

        print("=== CLEAN CHAIN ===")
        print("Genesis link: PASS")
        print("Event 1 -> Event 2: PASS")
        print("Event 2 -> Event 3: PASS")
        print(f"Verification: {clean_message}")

        # -------------------------------------------------
        # TAMPER WITH EVENT 2
        # -------------------------------------------------

        tampered = events.copy()

        tampered[1]["result"] = (
            "EVENT_2_REWRITTEN"
        )

        # Intentionally DO NOT recalculate event_hash.
        # This simulates silent log manipulation.
        modified_lines = [
            json.dumps(
                event,
                ensure_ascii=False,
                sort_keys=True,
            )
            for event in tampered
        ]

        path.write_text(
            "\n".join(modified_lines) + "\n",
            encoding="utf-8",
        )

        tampered_ok, tampered_message = (
            verify_audit_chain(path)
        )

        assert tampered_ok is False

        print("\n=== TAMPER ATTACK ===")
        print("Event 2 rewritten: YES")
        print("Stored hash updated: NO")
        print("Tamper detected: PASS")
        print(
            f"Detection reason: {tampered_message}"
        )

        # -------------------------------------------------
        # ATTACK 2 — DELETE EVENT 2
        # -------------------------------------------------

        path.write_text(
            json.dumps(
                events[0],
                ensure_ascii=False,
                sort_keys=True,
            )
            + "\n"
            + json.dumps(
                events[2],
                ensure_ascii=False,
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
        )

        deletion_ok, deletion_message = (
            verify_audit_chain(path)
        )

        assert deletion_ok is False

        print("\n=== DELETION ATTACK ===")
        print("Middle event deleted: YES")
        print("Chain continuity preserved: NO")
        print("Deletion detected: PASS")
        print(
            f"Detection reason: {deletion_message}"
        )

        print("\n=== FINAL VALIDATION ===")
        print("Valid audit chain: PASS")
        print("Modified event detection: PASS")
        print("Deleted event detection: PASS")
        print("Silent rewrite accepted: NO")

        print(
            "\nAUDIT CHAIN V2 — "
            "TAMPER-EVIDENCE VALIDATED"
        )


if __name__ == "__main__":
    main()
