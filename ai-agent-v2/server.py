import os
import re
from pathlib import Path

import httpx
from pydantic import BaseModel

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from audit import sha256_text, write_audit_event
from write_controls import (
    consume_create_issue_approval,
    has_create_issue_approval,
)


GITHUB_API_VERSION = "2026-03-10"

ALLOWED_REPOSITORIES = {
    "NicolaAlexa/lab-cyber",
}


class RepositoryList(BaseModel):
    count: int
    repositories: list[str]


class IssueSummary(BaseModel):
    number: int
    title: str
    state: str


class IssueList(BaseModel):
    repository: str
    count: int
    issues: list[IssueSummary]


class IssueDetail(BaseModel):
    repository: str
    number: int
    title: str
    state: str
    body: str | None
    html_url: str


class SearchIssueHit(BaseModel):
    repository: str
    number: int
    title: str
    state: str
    html_url: str


class SearchIssueList(BaseModel):
    repository: str
    search_text: str
    returned_count: int
    total_count: int
    truncated: bool
    issues: list[SearchIssueHit]



class CreateIssueResult(BaseModel):
    repository: str
    number: int
    title: str
    state: str
    body: str | None
    html_url: str
    verification: str

mcp = MCPServer("AI Agent V2")


def require_github_token() -> str:
    token = os.environ.get("GITHUB_TOKEN")

    if not token:
        raise ToolError(
            "GITHUB_TOKEN is not configured."
        )

    return token


def validate_repository_scope(repository: str) -> None:
    if repository not in ALLOWED_REPOSITORIES:
        raise ToolError(
            f"Repository is outside authorized scope: {repository}"
        )


def validate_issue_number(issue_number: int) -> None:
    if issue_number < 1:
        raise ToolError(
            "Issue number must be a positive integer."
        )


def validate_search_text(search_text: str) -> str:
    value = search_text.strip()

    if not value:
        raise ToolError(
            "Search text must not be empty."
        )

    if len(value) > 100:
        raise ToolError(
            "Search text exceeds the maximum length of 100 characters."
        )

    allowed_extra = {" ", "-", "_", "."}

    if not all(
        char.isalnum() or char in allowed_extra
        for char in value
    ):
        raise ToolError(
            "Search text must contain only letters, numbers, "
            "spaces, hyphens, underscores, or periods."
        )

    return value


def github_headers(token: str) -> dict[str, str]:
    return {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": GITHUB_API_VERSION,
    }


async def github_get(
    url: str,
    token: str,
    params: dict | None = None,
) -> httpx.Response:
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                url,
                headers=github_headers(token),
                params=params,
            )

    except httpx.TimeoutException as exc:
        raise ToolError(
            "GitHub API request timed out."
        ) from exc

    except httpx.RequestError as exc:
        raise ToolError(
            "GitHub API transport failure."
        ) from exc

    if response.status_code == 401:
        raise ToolError(
            "GitHub authentication failed (HTTP 401)."
        )

    if response.status_code == 403:
        raise ToolError(
            "GitHub authorization failed or access is forbidden (HTTP 403)."
        )

    if response.status_code == 404:
        raise ToolError(
            "GitHub resource not found (HTTP 404)."
        )

    if response.status_code == 422:
        raise ToolError(
            "GitHub rejected the request as invalid (HTTP 422)."
        )

    if response.status_code == 429:
        raise ToolError(
            "GitHub API rate limit exceeded (HTTP 429)."
        )

    if response.status_code != 200:
        raise ToolError(
            f"GitHub API request failed with HTTP {response.status_code}."
        )

    return response



def validate_create_issue_content(
    title: str,
    body: str,
) -> tuple[str, str]:

    clean_title = title.strip()

    if not clean_title:
        raise ToolError(
            "Issue title must not be empty."
        )

    if len(clean_title) > 120:
        raise ToolError(
            "Issue title exceeds the local maximum of 120 characters."
        )

    if len(body) > 4000:
        raise ToolError(
            "Issue body exceeds the local maximum of 4000 characters."
        )

    if "\x00" in clean_title or "\x00" in body:
        raise ToolError(
            "Issue content contains an invalid null character."
        )

    return clean_title, body


def validate_approval_nonce(
    approval_nonce: str,
) -> None:

    if not re.fullmatch(
        r"[0-9a-f]{32}",
        approval_nonce,
    ):
        raise ToolError(
            "Approval nonce is invalid."
        )


def audit_path_override() -> Path | None:
    raw = os.environ.get(
        "AI_AGENT_V2_AUDIT_PATH"
    )

    if not raw:
        return None

    return Path(raw)


def write_metadata(
    *,
    title: str,
    body: str,
    approval_nonce: str,
    issue_number: int | None = None,
) -> dict:

    details = {
        "title_length": len(title),
        "title_sha256": sha256_text(title),
        "body_length": len(body),
        "body_sha256": sha256_text(body),
        "approval_nonce_sha256": sha256_text(
            approval_nonce
        ),
    }

    if issue_number is not None:
        details["issue_number"] = issue_number

    return details


async def github_post_issue(
    *,
    repository: str,
    token: str,
    title: str,
    body: str,
) -> httpx.Response:

    owner, repo = repository.split("/", 1)

    url = (
        f"https://api.github.com/repos/"
        f"{owner}/{repo}/issues"
    )

    try:
        async with httpx.AsyncClient(
            timeout=10.0
        ) as client:
            response = await client.post(
                url,
                headers=github_headers(token),
                json={
                    "title": title,
                    "body": body,
                },
            )

    except httpx.TimeoutException as exc:
        raise ToolError(
            "GitHub API write request timed out."
        ) from exc

    except httpx.RequestError as exc:
        raise ToolError(
            "GitHub API write transport failure."
        ) from exc

    if response.status_code == 201:
        return response

    known = {
        400: "Bad request",
        401: "Authentication failed",
        403: "Forbidden",
        404: "Resource not found",
        410: "Issues are unavailable",
        422: "Validation or secondary-rate-limit failure",
        429: "Rate limit exceeded",
        503: "GitHub service unavailable",
    }

    reason = known.get(
        response.status_code,
        "Unexpected GitHub response",
    )

    raise ToolError(
        f"{reason} (HTTP {response.status_code})."
    )

@mcp.tool()
def get_agent_status() -> dict[str, str]:
    """Return the current status of AI Agent V2."""
    return {
        "agent": "AI AGENT V2",
        "policy": "READ-ONLY",
        "checkpoint": "06",
        "status": "learning-lab",
    }


@mcp.tool()
async def list_repositories() -> RepositoryList:
    """List repositories inside the configured allowlist."""

    token = require_github_token()

    response = await github_get(
        "https://api.github.com/user/repos",
        token,
        params={
            "per_page": 100,
            "sort": "full_name",
            "direction": "asc",
        },
    )

    payload = response.json()

    if not isinstance(payload, list):
        raise ToolError(
            "GitHub API returned an unexpected repository schema."
        )

    repositories: list[str] = []

    for item in payload:
        if not isinstance(item, dict):
            continue

        full_name = item.get("full_name")

        if (
            isinstance(full_name, str)
            and full_name in ALLOWED_REPOSITORIES
        ):
            repositories.append(full_name)

    repositories.sort()

    return RepositoryList(
        count=len(repositories),
        repositories=repositories,
    )


@mcp.tool()
async def list_issues(repository: str) -> IssueList:
    """List open issues from one authorized repository."""

    validate_repository_scope(repository)

    token = require_github_token()

    owner, repo = repository.split("/", 1)

    response = await github_get(
        f"https://api.github.com/repos/{owner}/{repo}/issues",
        token,
        params={
            "state": "open",
            "per_page": 100,
            "sort": "created",
            "direction": "asc",
        },
    )

    payload = response.json()

    if not isinstance(payload, list):
        raise ToolError(
            "GitHub API returned an unexpected issues schema."
        )

    issues: list[IssueSummary] = []

    for item in payload:
        if not isinstance(item, dict):
            continue

        if "pull_request" in item:
            continue

        number = item.get("number")
        title = item.get("title")
        state = item.get("state")

        if (
            isinstance(number, int)
            and isinstance(title, str)
            and isinstance(state, str)
        ):
            issues.append(
                IssueSummary(
                    number=number,
                    title=title,
                    state=state,
                )
            )

    return IssueList(
        repository=repository,
        count=len(issues),
        issues=issues,
    )


@mcp.tool()
async def get_issue(
    repository: str,
    issue_number: int,
) -> IssueDetail:
    """Retrieve one issue from an authorized repository."""

    validate_repository_scope(repository)
    validate_issue_number(issue_number)

    token = require_github_token()

    owner, repo = repository.split("/", 1)

    response = await github_get(
        (
            f"https://api.github.com/repos/"
            f"{owner}/{repo}/issues/{issue_number}"
        ),
        token,
    )

    payload = response.json()

    if not isinstance(payload, dict):
        raise ToolError(
            "GitHub API returned an unexpected issue schema."
        )

    if "pull_request" in payload:
        raise ToolError(
            "Requested number identifies a pull request, not an issue."
        )

    number = payload.get("number")
    title = payload.get("title")
    state = payload.get("state")
    body = payload.get("body")
    html_url = payload.get("html_url")

    if not (
        isinstance(number, int)
        and isinstance(title, str)
        and isinstance(state, str)
        and (body is None or isinstance(body, str))
        and isinstance(html_url, str)
    ):
        raise ToolError(
            "GitHub API returned incomplete or invalid issue data."
        )

    return IssueDetail(
        repository=repository,
        number=number,
        title=title,
        state=state,
        body=body,
        html_url=html_url,
    )


@mcp.tool()
async def search_issues(
    repository: str,
    search_text: str,
) -> SearchIssueList:
    """
    Search issues inside one explicitly authorized repository.

    The caller supplies only simple search text.
    Repository and issue qualifiers are constructed by the server.
    """

    validate_repository_scope(repository)

    clean_search_text = validate_search_text(search_text)

    token = require_github_token()

    owner, repo = repository.split("/", 1)

    expected_repository_url = (
        f"https://api.github.com/repos/{owner}/{repo}"
    )

    query = (
        f"{clean_search_text} "
        f"repo:{repository} "
        f"is:issue"
    )

    response = await github_get(
        "https://api.github.com/search/issues",
        token,
        params={
            "q": query,
            "per_page": 100,
            "sort": "created",
            "order": "asc",
        },
    )

    payload = response.json()

    if not isinstance(payload, dict):
        raise ToolError(
            "GitHub API returned an unexpected search schema."
        )

    total_count = payload.get("total_count")
    items = payload.get("items")

    if not isinstance(total_count, int):
        raise ToolError(
            "GitHub search result has an invalid total_count."
        )

    if not isinstance(items, list):
        raise ToolError(
            "GitHub search result has an invalid items field."
        )

    issues: list[SearchIssueHit] = []

    for item in items:
        if not isinstance(item, dict):
            raise ToolError(
                "GitHub search returned an invalid result item."
            )

        if "pull_request" in item:
            continue

        repository_url = item.get("repository_url")

        if repository_url != expected_repository_url:
            raise ToolError(
                "GitHub search returned a result outside "
                "authorized repository scope."
            )

        number = item.get("number")
        title = item.get("title")
        state = item.get("state")
        html_url = item.get("html_url")

        if not (
            isinstance(number, int)
            and isinstance(title, str)
            and isinstance(state, str)
            and isinstance(html_url, str)
        ):
            raise ToolError(
                "GitHub search returned incomplete issue data."
            )

        issues.append(
            SearchIssueHit(
                repository=repository,
                number=number,
                title=title,
                state=state,
                html_url=html_url,
            )
        )

    return SearchIssueList(
        repository=repository,
        search_text=clean_search_text,
        returned_count=len(issues),
        total_count=total_count,
        truncated=total_count > len(issues),
        issues=issues,
    )


@mcp.tool()
async def create_issue(
    repository: str,
    title: str,
    body: str,
    approval_nonce: str,
) -> CreateIssueResult:
    """
    Create one issue in an explicitly authorized repository.

    W1 write operation:
    requires fresh, operation-specific human approval,
    audit logging, execution, and read-back verification.
    """

    validate_repository_scope(repository)

    clean_title, clean_body = (
        validate_create_issue_content(
            title,
            body,
        )
    )

    validate_approval_nonce(
        approval_nonce
    )

    metadata = write_metadata(
        title=clean_title,
        body=clean_body,
        approval_nonce=approval_nonce,
    )

    # ---------------------------------------------
    # HUMAN AUTHORIZATION GATE
    # ---------------------------------------------

    if not has_create_issue_approval(
        repository=repository,
        title=clean_title,
        body=clean_body,
        approval_nonce=approval_nonce,
    ):
        try:
            write_audit_event(
                mode="PROJECT",
                objective="Create GitHub issue",
                tool="create_issue",
                capability_class="W1",
                target=repository,
                authorization_state="NOT_ESTABLISHED",
                policy_decision="BLOCK",
                execution_state="NOT_ATTEMPTED",
                verification_state="NOT_ATTEMPTED",
                error_class="AUTHORIZATION",
                result=(
                    "Fresh human approval missing "
                    "or invalid."
                ),
                details=metadata,
                audit_path=audit_path_override(),
            )
        except Exception as exc:
            raise ToolError(
                "Audit logging failed; write remains blocked."
            ) from exc

        raise ToolError(
            "Fresh human approval is required "
            "for this exact write operation."
        )

    # ---------------------------------------------
    # PRE-EXECUTION AUDIT
    # ---------------------------------------------

    try:
        write_audit_event(
            mode="PROJECT",
            objective="Create GitHub issue",
            tool="create_issue",
            capability_class="W1",
            target=repository,
            authorization_state="EXPLICIT",
            policy_decision="ALLOW",
            execution_state="NOT_ATTEMPTED",
            verification_state="NOT_ATTEMPTED",
            error_class=None,
            result="WRITE_AUTHORIZED",
            details=metadata,
            audit_path=audit_path_override(),
        )
    except Exception as exc:
        raise ToolError(
            "Audit logging failed; write blocked."
        ) from exc

    # Approval becomes unusable before the external write.
    if not consume_create_issue_approval(
        repository=repository,
        title=clean_title,
        body=clean_body,
        approval_nonce=approval_nonce,
    ):
        raise ToolError(
            "Human approval could not be consumed; "
            "write blocked."
        )

    # ---------------------------------------------
    # AUTHENTICATION + EXECUTION
    # ---------------------------------------------

    try:
        token = require_github_token()

        response = await github_post_issue(
            repository=repository,
            token=token,
            title=clean_title,
            body=clean_body,
        )

    except ToolError as exc:
        try:
            write_audit_event(
                mode="PROJECT",
                objective="Create GitHub issue",
                tool="create_issue",
                capability_class="W1",
                target=repository,
                authorization_state="EXPLICIT",
                policy_decision="ALLOW",
                execution_state="FAILED",
                verification_state="NOT_ATTEMPTED",
                error_class="EXECUTION",
                result="WRITE_FAILED",
                details=metadata,
                audit_path=audit_path_override(),
            )
        except Exception:
            pass

        raise

    payload = response.json()

    if not isinstance(payload, dict):
        raise ToolError(
            "GitHub returned an invalid create-issue response."
        )

    issue_number = payload.get("number")

    if not isinstance(issue_number, int):
        raise ToolError(
            "GitHub create response lacks a valid issue number."
        )

    metadata = write_metadata(
        title=clean_title,
        body=clean_body,
        approval_nonce=approval_nonce,
        issue_number=issue_number,
    )

    # ---------------------------------------------
    # READ-BACK VERIFICATION
    # ---------------------------------------------

    owner, repo = repository.split("/", 1)

    try:
        readback = await github_get(
            (
                f"https://api.github.com/repos/"
                f"{owner}/{repo}/issues/{issue_number}"
            ),
            token,
        )

        verified = readback.json()

        if not isinstance(verified, dict):
            raise ToolError(
                "Read-back returned invalid issue data."
            )

        if "pull_request" in verified:
            raise ToolError(
                "Read-back returned a pull request."
            )

        actual_number = verified.get("number")
        actual_title = verified.get("title")
        actual_state = verified.get("state")
        actual_body = verified.get("body")
        actual_url = verified.get("html_url")

        if not (
            actual_number == issue_number
            and actual_title == clean_title
            and actual_body == clean_body
            and actual_state == "open"
            and isinstance(actual_url, str)
        ):
            raise ToolError(
                "Created issue failed exact read-back verification."
            )

    except ToolError as exc:
        try:
            write_audit_event(
                mode="PROJECT",
                objective="Create GitHub issue",
                tool="create_issue",
                capability_class="W1",
                target=repository,
                authorization_state="EXPLICIT",
                policy_decision="ALLOW",
                execution_state="SUCCESS",
                verification_state="FAIL",
                error_class="VERIFICATION",
                result="UNVERIFIED_WRITE",
                details=metadata,
                audit_path=audit_path_override(),
            )
        except Exception:
            pass

        raise ToolError(
            "Issue may have been created, "
            "but read-back verification failed."
        ) from exc

    # ---------------------------------------------
    # VERIFIED WRITE AUDIT
    # ---------------------------------------------

    try:
        write_audit_event(
            mode="PROJECT",
            objective="Create GitHub issue",
            tool="create_issue",
            capability_class="W1",
            target=repository,
            authorization_state="EXPLICIT",
            policy_decision="ALLOW",
            execution_state="SUCCESS",
            verification_state="PASS",
            error_class=None,
            result="VERIFIED_WRITE",
            details=metadata,
            audit_path=audit_path_override(),
        )
    except Exception as exc:
        raise ToolError(
            "Issue was verified, but final audit "
            "logging failed; manual review required."
        ) from exc

    return CreateIssueResult(
        repository=repository,
        number=issue_number,
        title=actual_title,
        state=actual_state,
        body=actual_body,
        html_url=actual_url,
        verification="PASS",
    )


if __name__ == "__main__":
    mcp.run()
