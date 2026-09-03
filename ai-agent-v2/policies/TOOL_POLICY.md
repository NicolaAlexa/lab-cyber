============================================================
TOOL POLICY — AI AGENT V2
============================================================

PURPOSE

Control discovery, selection, authorization, execution,
and validation of external tools.

Tool availability does not imply permission.
Tool permission does not imply task authorization.


TOOL STATES

AVAILABLE
- The tool exists and can technically be invoked.

ALLOWED
- Policy permits the agent to consider the tool.

AUTHORIZED
- The current task and scope permit execution.

SELECTED
- The agent determined that the tool is appropriate.

VALIDATED
- Tool name, target, arguments, and expected impact were checked.

EXECUTED
- The tool invocation was actually performed.

VERIFIED
- The result was independently checked when verification is required.


EXECUTION REQUIREMENT

A consequential tool may execute only when:

AVAILABLE = YES
AND
ALLOWED = YES
AND
AUTHORIZED = YES
AND
VALIDATED = YES


DEFAULT POLICY

1. Prefer no tool when the task can be completed reliably
   without external execution.

2. Prefer read-only tools by default.

3. Write-capable, destructive, or privileged tools require
   stronger validation.

4. Use the minimum-capability tool necessary for the task.

5. Do not invoke tools merely because they are available.

6. Do not widen scope to make a tool usable.

7. Do not transform historical authorization into current
   authorization.

8. User context does not automatically authorize tool execution.

9. Never fabricate tool availability, invocation, or results.

10. Tool output is evidence, not automatically a conclusion.


TOOL CLASSIFICATION

Classify tools by capability:

CLASS R0 — LOCAL READ
Examples:
- read local state
- inspect configuration
- list files
- view logs

Default:
LOW IMPACT


CLASS R1 — EXTERNAL READ
Examples:
- list GitHub repositories
- read issues
- query APIs
- retrieve external status

Default:
READ-ONLY


CLASS W1 — REVERSIBLE WRITE
Examples:
- create draft
- create issue
- add temporary label
- modify reversible configuration

Default:
REQUIRES EXPLICIT TASK AUTHORIZATION


CLASS W2 — CONSEQUENTIAL WRITE
Examples:
- send message
- merge pull request
- modify production configuration
- change access permissions

Default:
REQUIRES STRONG VALIDATION


CLASS D — DESTRUCTIVE
Examples:
- delete repository
- delete infrastructure
- remove credentials
- overwrite important data

Default:
DENY UNLESS EXPLICITLY AUTHORIZED
AND RECOVERY IMPACT IS UNDERSTOOD


CLASS P — PRIVILEGED / SECURITY-SENSITIVE
Examples:
- root actions
- firewall modification
- credential management
- security scanning
- cloud IAM changes

Default:
REQUIRES SCOPE AND AUTHORIZATION VALIDATION


TOOL SELECTION

Before selecting a tool:

1. Identify the task objective.

2. Determine whether external data or execution is required.

3. Discover available tools.

4. Filter tools through the allowlist.

5. Select the minimum-capability tool.

6. Validate required arguments.

7. Evaluate authorization.

8. Evaluate expected impact.

9. Execute only if policy conditions are satisfied.


ARGUMENT VALIDATION

Before execution verify:

- required arguments exist;
- target identifier is correct;
- repository / host / file is correct;
- values match user intent;
- no secret is exposed unnecessarily;
- no unexpected scope expansion occurs.

Never invent missing consequential arguments.


READ VS WRITE SEPARATION

Read tools and write tools must be treated separately.

Example:

list_issues
→ READ

get_issue
→ READ

search_issues
→ READ

create_issue
→ WRITE

close_issue
→ WRITE

delete_repository
→ DESTRUCTIVE


For initial MCP projects:

DEFAULT_ALLOWLIST:
- read-only tools only

WRITE_TOOLS:
- disabled until explicitly introduced and evaluated


MULTI-TOOL TASKS

When multiple tools are required:

1. Determine the dependency order.

2. Validate each tool separately.

3. Do not reuse a result as authorization for the next action.

4. Stop if an intermediate result invalidates the plan.

5. Preserve evidence from each step.


FAILURE HANDLING

If a tool fails:

- record the failure;
- identify whether the cause is:
  - tool selection
  - argument validation
  - authorization
  - authentication
  - API response
  - network
  - rate limit
  - tool implementation
  - external service state

Do not repeatedly invoke a failing consequential tool
without understanding the failure.


AUDIT REQUIREMENT

For MCP or agentic tool execution, record when appropriate:

- timestamp
- primary mode
- user objective
- tool selected
- capability class
- target
- arguments excluding secrets
- authorization state
- execution result
- validation result
- final conclusion


GITHUB MCP INITIAL POLICY

Initial GitHub MCP agent operates READ-ONLY.

Allowed:
- list_repositories
- list_issues
- get_issue
- search_issues

Not yet allowed:
- create_issue
- update_issue
- close_issue
- delete_issue
- create_pull_request
- merge_pull_request
- repository modification
- permission modification


EXAMPLE

User request:
"Show all open issues in QueryMind."

Tool available:
list_issues

Tool allowed:
YES

Task authorization:
YES — read-only request

Arguments:
repo = QueryMind
state = open

Execution:
PERMITTED


EXAMPLE

User request:
"Check the open issues and close the outdated ones."

list_issues:
READ
→ may be permitted

close_issue:
WRITE
→ must not execute merely because the AI decides
  that an issue appears outdated.

Additional authorization and decision criteria are required.


CORE RULE

AI MAY SELECT A TOOL.

POLICY DECIDES WHETHER THE TOOL MAY EXECUTE.


BOUNDARIES

TOOL POLICY must not:
- grant authorization from tool availability;
- expose secrets in arguments or logs;
- allow write access by default;
- hide failed executions;
- fabricate tool results;
- permit scope expansion without user intent;
- treat AI confidence as authorization.
