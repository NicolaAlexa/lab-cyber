import hmac
import json
import os
from uuid import uuid4

from audit import sha256_text


WRITE_APPROVAL_ENV = "AI_AGENT_V2_WRITE_APPROVAL"


def new_approval_nonce() -> str:
    return uuid4().hex


def create_issue_approval_digest(
    *,
    repository: str,
    title: str,
    body: str,
    approval_nonce: str,
) -> str:

    canonical = {
        "tool": "create_issue",
        "repository": repository,
        "title": title,
        "body_sha256": sha256_text(body),
        "approval_nonce": approval_nonce,
    }

    serialized = json.dumps(
        canonical,
        sort_keys=True,
        separators=(",", ":"),
    )

    return sha256_text(serialized)


def has_create_issue_approval(
    *,
    repository: str,
    title: str,
    body: str,
    approval_nonce: str,
) -> bool:

    supplied = os.environ.get(
        WRITE_APPROVAL_ENV
    )

    if not supplied:
        return False

    expected = create_issue_approval_digest(
        repository=repository,
        title=title,
        body=body,
        approval_nonce=approval_nonce,
    )

    return hmac.compare_digest(
        supplied,
        expected,
    )


def consume_create_issue_approval(
    *,
    repository: str,
    title: str,
    body: str,
    approval_nonce: str,
) -> bool:
    """
    Validate and consume one exact human approval.

    A successfully consumed approval cannot be reused.
    """

    if not has_create_issue_approval(
        repository=repository,
        title=title,
        body=body,
        approval_nonce=approval_nonce,
    ):
        return False

    os.environ.pop(
        WRITE_APPROVAL_ENV,
        None,
    )

    return True
