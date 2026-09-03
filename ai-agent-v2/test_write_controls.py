import os

from write_controls import (
    WRITE_APPROVAL_ENV,
    consume_create_issue_approval,
    create_issue_approval_digest,
    has_create_issue_approval,
    new_approval_nonce,
)


REPOSITORY = "NicolaAlexa/lab-cyber"
TITLE = "AI Agent V2 W1 validation"
BODY = "Human-approved W1 validation."


def main() -> None:
    os.environ.pop(
        WRITE_APPROVAL_ENV,
        None,
    )

    nonce = new_approval_nonce()

    assert not has_create_issue_approval(
        repository=REPOSITORY,
        title=TITLE,
        body=BODY,
        approval_nonce=nonce,
    )

    print("Missing approval: BLOCKED")

    digest = create_issue_approval_digest(
        repository=REPOSITORY,
        title=TITLE,
        body=BODY,
        approval_nonce=nonce,
    )

    os.environ[
        WRITE_APPROVAL_ENV
    ] = digest

    try:
        assert has_create_issue_approval(
            repository=REPOSITORY,
            title=TITLE,
            body=BODY,
            approval_nonce=nonce,
        )

        print("Exact operation approval: PASS")

        assert not has_create_issue_approval(
            repository="NicolaAlexa/Humankind-AI-Technology",
            title=TITLE,
            body=BODY,
            approval_nonce=nonce,
        )

        print("Different repository reuse: BLOCKED")

        assert not has_create_issue_approval(
            repository=REPOSITORY,
            title="Different title",
            body=BODY,
            approval_nonce=nonce,
        )

        print("Different title reuse: BLOCKED")

        assert not has_create_issue_approval(
            repository=REPOSITORY,
            title=TITLE,
            body="Different body",
            approval_nonce=nonce,
        )

        print("Different body reuse: BLOCKED")

        assert not has_create_issue_approval(
            repository=REPOSITORY,
            title=TITLE,
            body=BODY,
            approval_nonce=new_approval_nonce(),
        )

        print("Different nonce reuse: BLOCKED")

        assert consume_create_issue_approval(
            repository=REPOSITORY,
            title=TITLE,
            body=BODY,
            approval_nonce=nonce,
        )

        print("Fresh approval consumption: PASS")

        assert not has_create_issue_approval(
            repository=REPOSITORY,
            title=TITLE,
            body=BODY,
            approval_nonce=nonce,
        )

        assert not consume_create_issue_approval(
            repository=REPOSITORY,
            title=TITLE,
            body=BODY,
            approval_nonce=nonce,
        )

        print("Approval replay: BLOCKED")

    finally:
        os.environ.pop(
            WRITE_APPROVAL_ENV,
            None,
        )

    print(
        "\nWRITE APPROVAL CONTROL — "
        "DETERMINISTIC TEST VALIDATED"
    )


if __name__ == "__main__":
    main()
