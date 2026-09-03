import hashlib
import hmac
import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent

LEGACY_AUDIT_PATH = ROOT / "audit" / "events.jsonl"
DEFAULT_AUDIT_PATH = ROOT / "audit" / "events-v2.jsonl"

GENESIS_HASH = "0" * 64


SECRET_PATTERNS = [
    re.compile(r"github_pat_[A-Za-z0-9_]+"),
    re.compile(r"gh[pousr]_[A-Za-z0-9_]+"),
    re.compile(
        r"(?i)(Authorization:\s*Bearer\s+)[^\s]+"
    ),
    re.compile(
        r"(?i)(GITHUB_TOKEN\s*=\s*)[^\s]+"
    ),
]


def utc_timestamp() -> str:
    return datetime.now(
        timezone.utc
    ).isoformat()


def sha256_text(value: str) -> str:
    return hashlib.sha256(
        value.encode("utf-8")
    ).hexdigest()


def redact_string(value: str) -> str:
    redacted = value

    for pattern in SECRET_PATTERNS:
        if pattern.pattern.startswith("(?i)("):
            redacted = pattern.sub(
                r"\1[REDACTED]",
                redacted,
            )
        else:
            redacted = pattern.sub(
                "[REDACTED]",
                redacted,
            )

    return redacted


def sanitize(value: Any) -> Any:
    if isinstance(value, str):
        return redact_string(value)

    if isinstance(value, dict):
        return {
            str(key): sanitize(item)
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [
            sanitize(item)
            for item in value
        ]

    if isinstance(value, tuple):
        return [
            sanitize(item)
            for item in value
        ]

    return value


def canonical_json(
    value: dict[str, Any],
) -> str:
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )


def calculate_event_hash(
    event_without_hash: dict[str, Any],
) -> str:
    return sha256_text(
        canonical_json(
            event_without_hash
        )
    )


def get_previous_hash(
    path: Path,
) -> str:

    if not path.is_file():
        return GENESIS_HASH

    lines = path.read_text(
        encoding="utf-8"
    ).splitlines()

    if not lines:
        return GENESIS_HASH

    try:
        last_event = json.loads(
            lines[-1]
        )
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            "Audit chain contains malformed JSON."
        ) from exc

    event_hash = last_event.get(
        "event_hash"
    )

    if not isinstance(
        event_hash,
        str,
    ):
        raise RuntimeError(
            "Audit chain last event has no valid event_hash."
        )

    return event_hash


def write_audit_event(
    *,
    mode: str,
    objective: str,
    tool: str,
    capability_class: str,
    target: str,
    authorization_state: str,
    policy_decision: str,
    execution_state: str,
    verification_state: str,
    error_class: str | None,
    result: str,
    details: dict[str, Any] | None = None,
    audit_path: Path | None = None,
) -> dict[str, Any]:

    path = audit_path or DEFAULT_AUDIT_PATH

    previous_hash = get_previous_hash(
        path
    )

    event = {
        "event_id": str(uuid.uuid4()),
        "timestamp_utc": utc_timestamp(),
        "mode": mode,
        "objective": objective,
        "tool": tool,
        "capability_class": capability_class,
        "target": target,
        "authorization_state": authorization_state,
        "policy_decision": policy_decision,
        "execution_state": execution_state,
        "verification_state": verification_state,
        "error_class": error_class,
        "result": result,
        "details": details or {},
        "previous_hash": previous_hash,
    }

    safe_event = sanitize(event)

    event_hash = calculate_event_hash(
        safe_event
    )

    safe_event["event_hash"] = (
        event_hash
    )

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    serialized = json.dumps(
        safe_event,
        ensure_ascii=False,
        sort_keys=True,
    )

    with path.open(
        "a",
        encoding="utf-8",
    ) as handle:
        handle.write(serialized)
        handle.write("\n")

    return safe_event


def verify_audit_chain(
    audit_path: Path | None = None,
) -> tuple[bool, str]:

    path = audit_path or DEFAULT_AUDIT_PATH

    if not path.is_file():
        return (
            True,
            "Audit chain is empty.",
        )

    previous_expected = (
        GENESIS_HASH
    )

    lines = path.read_text(
        encoding="utf-8"
    ).splitlines()

    for index, line in enumerate(
        lines,
        start=1,
    ):
        try:
            event = json.loads(
                line
            )
        except json.JSONDecodeError:
            return (
                False,
                f"Malformed JSON at event {index}.",
            )

        stored_hash = event.pop(
            "event_hash",
            None,
        )

        if not isinstance(
            stored_hash,
            str,
        ):
            return (
                False,
                f"Missing event_hash at event {index}.",
            )

        previous_hash = event.get(
            "previous_hash"
        )

        if previous_hash != previous_expected:
            return (
                False,
                f"Broken previous_hash at event {index}.",
            )

        calculated_hash = (
            calculate_event_hash(
                event
            )
        )

        if not hmac.compare_digest(
            stored_hash,
            calculated_hash,
        ):
            return (
                False,
                f"Hash mismatch at event {index}.",
            )

        previous_expected = (
            stored_hash
        )

    return (
        True,
        f"Audit chain valid: {len(lines)} events.",
    )
