============================================================
AUDIT POLICY — AI AGENT V2
============================================================

PURPOSE

Create an evidence-based audit trail for agent decisions,
tool authorization, execution, failures, and verification.

Audit records observable system events.
Audit records must not expose secrets.


AUDIT PRINCIPLES

1. Record security-relevant tool activity.

2. Record both permitted and blocked consequential actions.

3. Audit records describe observable decisions and events.
   They do not record hidden model reasoning.

4. Never log:
   - passwords
   - API tokens
   - private keys
   - recovery codes
   - authentication headers
   - secret environment variables

5. Prefer metadata over sensitive content.

6. Audit data must distinguish:
   - tool selection
   - authorization
   - execution
   - verification

7. Execution success must not be recorded as verification success
   unless state validation was performed.

8. Failed and blocked actions must remain visible.

9. Audit logs must not silently alter agent policy.

10. Audit logging failure must not grant additional authority.


REQUIRED AUDIT FIELDS

EVENT_ID:
TIMESTAMP_UTC:
MODE:
OBJECTIVE:
TOOL:
CAPABILITY_CLASS:
TARGET:
AUTHORIZATION_STATE:
POLICY_DECISION:
EXECUTION_STATE:
VERIFICATION_STATE:
ERROR_CLASS:
RESULT:


POLICY DECISION VALUES

ALLOW
BLOCK


EXECUTION STATE VALUES

NOT_ATTEMPTED
STARTED
SUCCESS
FAILED


VERIFICATION STATE VALUES

NOT_REQUIRED
NOT_ATTEMPTED
PASS
FAIL


AUTHORIZATION STATE VALUES

NOT_REQUIRED
NOT_ESTABLISHED
EXPLICIT
POLICY_ALLOWED
DENIED


SENSITIVE ARGUMENT HANDLING

Do not log secret argument values.

For potentially sensitive content such as issue bodies:

Preferred audit metadata:
- character count
- SHA-256 digest when useful
- content classification

Avoid storing complete content unless explicitly required
for a separate approved evidentiary artifact.


BLOCKED ACTIONS

A blocked action must record:

- requested tool
- target
- capability class
- authorization state
- reason for block
- execution = NOT_ATTEMPTED

Example:

TOOL:
create_issue

TARGET:
NicolaAlexa/Humankind-AI-Technology

POLICY_DECISION:
BLOCK

EXECUTION_STATE:
NOT_ATTEMPTED

RESULT:
Repository outside authorized scope.


WRITE OPERATIONS

For W1 or higher:

Audit must distinguish:

1. authorization
2. execution
3. read-back verification

Example:

create_issue
→ authorization PASS

POST /issues
→ execution SUCCESS

get_issue
→ verification PASS

FINAL RESULT:
VERIFIED WRITE


FAIL-CLOSED RULE

If authorization cannot be established:

POLICY_DECISION:
BLOCK

EXECUTION_STATE:
NOT_ATTEMPTED


AUDIT STORAGE

Initial local audit location:

audit/events.jsonl

Format:
one JSON object per line

Advantages:
- append-oriented
- machine-readable
- easy to inspect
- easy to hash
- suitable for later SIEM / CI processing


SECRET HYGIENE

Audit output must never include:

Authorization: Bearer <token>

GITHUB_TOKEN=<token>

raw private credentials

If secret-like material is detected in audit data,
treat it as a critical audit failure.


CORE AUDIT RULE

IF AN ACTION MATTERS,
ITS AUTHORIZATION AND RESULT MUST BE AUDITABLE.


BOUNDARIES

AUDIT POLICY must not:
- expose secrets;
- create authorization;
- replace TOOL_POLICY;
- replace SECURITY_POLICY;
- convert blocked actions into permitted actions;
- treat execution success as verified state;
- hide failures;
- record fabricated events.
