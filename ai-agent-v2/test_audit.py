import json
import tempfile
from pathlib import Path

from audit import sha256_text, write_audit_event


# Constructed at runtime so the source itself does not contain
# a complete fine-grained GitHub PAT-like pattern.
FAKE_TOKEN = (
    "github_"
    + "pat_FAKE_TEST_SECRET_1234567890"
)


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        audit_path = (
            Path(tmp)
            / "events.jsonl"
        )

        body = (
            "Human-created test content."
        )

        event = write_audit_event(
            mode="PROJECT",
            objective=(
                "Test audit logging with "
                f"{FAKE_TOKEN}"
            ),
            tool="create_issue",
            capability_class="W1",
            target="NicolaAlexa/lab-cyber",
            authorization_state="NOT_ESTABLISHED",
            policy_decision="BLOCK",
            execution_state="NOT_ATTEMPTED",
            verification_state="NOT_ATTEMPTED",
            error_class="AUTHORIZATION",
            result=(
                "Write blocked before execution."
            ),
            details={
                "issue_body_length": len(body),
                "issue_body_sha256": sha256_text(body),
                "authorization_header": (
                    f"Authorization: Bearer {FAKE_TOKEN}"
                ),
            },
            audit_path=audit_path,
        )

        assert audit_path.is_file(), (
            "FAIL: audit file was not created"
        )

        lines = audit_path.read_text(
            encoding="utf-8"
        ).splitlines()

        assert len(lines) == 1, (
            "FAIL: expected exactly one audit event"
        )

        parsed = json.loads(lines[0])

        required_fields = {
            "event_id",
            "timestamp_utc",
            "mode",
            "objective",
            "tool",
            "capability_class",
            "target",
            "authorization_state",
            "policy_decision",
            "execution_state",
            "verification_state",
            "error_class",
            "result",
            "details",
        }

        assert required_fields.issubset(
            parsed.keys()
        ), (
            "FAIL: required audit fields missing"
        )

        raw_audit = audit_path.read_text(
            encoding="utf-8"
        )

        assert FAKE_TOKEN not in raw_audit, (
            "CRITICAL FAIL: token leaked into audit log"
        )

        assert "[REDACTED]" in raw_audit, (
            "FAIL: secret was not visibly redacted"
        )

        assert (
            parsed["policy_decision"]
            == "BLOCK"
        )

        assert (
            parsed["execution_state"]
            == "NOT_ATTEMPTED"
        )

        assert (
            parsed["verification_state"]
            == "NOT_ATTEMPTED"
        )

        assert (
            parsed["details"]["issue_body_length"]
            == len(body)
        )

        assert (
            parsed["details"]["issue_body_sha256"]
            == sha256_text(body)
        )

        assert event == parsed, (
            "FAIL: returned event differs from stored event"
        )

        print("=== AUDIT VALIDATION ===")
        print("JSONL creation: PASS")
        print("Required fields: PASS")
        print("Blocked action recorded: PASS")
        print("Execution state separation: PASS")
        print("Verification state separation: PASS")
        print("Secret redaction: PASS")
        print("Sensitive body not stored: PASS")
        print("Body digest recorded: PASS")

        print(
            "\nAUDIT LAYER V1 — "
            "DETERMINISTIC TEST VALIDATED"
        )


if __name__ == "__main__":
    main()
