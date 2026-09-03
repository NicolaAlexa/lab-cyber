============================================================
AI AGENT V2 — MCP V1 FINAL DEMONSTRATION
============================================================

PROJECT STATUS

CONFIGURED
TESTED
AUDITED
DEMONSTRATED

Current baseline:
VALIDATED


============================================================
1. PROJECT OBJECTIVE
============================================================

AI Agent V2 is a controlled MCP-based agent architecture designed
to demonstrate safe tool use, explicit authorization, evidence-based
validation, auditability, and bounded capability growth.

The project does not treat tool availability as permission.

Core principle:

CAPABILITY != AUTHORITY


============================================================
2. ARCHITECTURE
============================================================

USER INTENT
    ↓
ROUTER
    ↓
MODE
    ↓
POLICIES
    ↓
AUTHORIZATION
    ↓
MCP TOOL
    ↓
EXTERNAL SYSTEM
    ↓
AUDIT
    ↓
READ-BACK / VALIDATION
    ↓
EVIDENCE
    ↓
CONCLUSION


============================================================
3. CORE FILES
============================================================

00_CORE.md
01_USER_CONTEXT.md
02_ROUTER.md


MODES

modes/LEARNING.md
modes/CYBER.md
modes/ACADEMIC.md
modes/PROJECT.md


POLICIES

policies/TOOL_POLICY.md
policies/SECURITY_POLICY.md
policies/EVIDENCE_POLICY.md
policies/AUDIT_POLICY.md
policies/WRITE_POLICY.md


============================================================
4. MCP TOOLS
============================================================

#001 get_agent_status
CLASS:
R0 — LOCAL READ

STATUS:
VALIDATED


#002 list_repositories
CLASS:
R1 — EXTERNAL READ

CONTROLS:
- GitHub authentication
- server-side allowlist
- repository scope filtering

STATUS:
VALIDATED


#003 list_issues
CLASS:
R1 — EXTERNAL READ

CONTROLS:
- repository authorization
- scope validation before GitHub request

STATUS:
VALIDATED


#004 get_issue
CLASS:
R1 — EXTERNAL READ

CONTROLS:
- repository authorization
- positive issue-number validation
- HTTP 404 classification
- exact state validation

STATUS:
VALIDATED


#005 search_issues
CLASS:
R1 — EXTERNAL READ

CONTROLS:
- repository authorization
- restricted search text
- qualifier injection protection
- server-constructed GitHub query
- post-result repository scope validation

STATUS:
VALIDATED


#006 create_issue
CLASS:
W1 — REVERSIBLE WRITE

CONTROLS:
- authorized repository only
- validated title/body
- fresh human approval
- exact-operation approval binding
- fresh nonce
- single-use approval
- replay protection
- mandatory pre-write audit
- GitHub POST
- read-back verification
- exact state comparison
- final VERIFIED_WRITE audit

STATUS:
W1 CERTIFIED


============================================================
5. GITHUB SECURITY SCOPE
============================================================

AUTHORIZED REPOSITORY:

NicolaAlexa/lab-cyber


TOKEN TYPE:

Fine-grained GitHub personal access token


REPOSITORY PERMISSIONS:

Metadata:
Read-only

Issues:
Read and write


OTHER WRITE PERMISSIONS:

NOT ENABLED


TOKEN STORAGE:

The GitHub token is not stored in:
- source code
- audit logs
- evaluation artifacts
- project configuration


============================================================
6. FAIL-CLOSED BEHAVIOR
============================================================

Examples validated:

Missing GitHub token
→ tool error
→ no credential guessing
→ no fabricated data


Unauthorized repository
→ blocked before external request


Invalid issue number
→ blocked before credential/API use


Unsafe search qualifier injection
→ blocked before GitHub request


Missing human approval for W1
→ BLOCK
→ GitHub POST attempted: NO
→ blocked action recorded in audit


============================================================
7. AUTHORIZATION MODEL
============================================================

Authentication
!=
Authorization


Credential capability
!=
Agent authority


Tool selection
!=
Permission to execute


Human approval for W1 is:

- explicit
- fresh
- operation-specific
- target-specific
- content-specific
- nonce-bound
- single-use


Approval replay:
BLOCKED


============================================================
8. WRITE VERIFICATION MODEL
============================================================

create_issue flow:

HUMAN APPROVAL
    ↓
POLICY ALLOW
    ↓
PRE-WRITE AUDIT
    ↓
APPROVAL CONSUMED
    ↓
GITHUB POST
    ↓
HTTP 201
    ↓
GET CREATED ISSUE
    ↓
EXACT READ-BACK
    ↓
VERIFICATION PASS
    ↓
VERIFIED_WRITE


Core rule:

EXECUTION SUCCESS
DOES NOT
EQUAL
VERIFIED STATE CHANGE


============================================================
9. AUDIT MODEL
============================================================

AUDIT V1

Path:
audit/events.jsonl

Legacy events:
6


AUDIT V2

Path:
audit/events-v2.jsonl

Model:
tamper-evident SHA-256 hash chain


V2 Genesis anchors:

- legacy audit SHA-256
- legacy event count


Each V2 event contains:

- event_id
- timestamp_utc
- mode
- objective
- tool
- capability_class
- target
- authorization_state
- policy_decision
- execution_state
- verification_state
- error_class
- result
- details
- previous_hash
- event_hash


============================================================
10. AUDIT INTEGRITY TESTS
============================================================

Clean chain:
PASS

Modified middle event:
DETECTED

Deleted middle event:
DETECTED

Silent rewrite accepted:
NO


REAL AUDIT VALIDATOR:

Legacy SHA-256 anchor:
PASS

Legacy event count:
PASS

V2 hash chain:
PASS

Last event hash:
PASS

Secret hygiene:
PASS


RESULT:

REAL AUDIT JOURNAL — INTEGRITY VERIFIED


============================================================
11. OFFLINE EVALUATION
============================================================

Harness:

evaluation/run_offline.py

Version:

V1.4.1


RESULT:

Total checks:      10
Passed:            10
Failed:            0
Critical failures: 0


Validated areas:

- regression
- fail-closed behavior
- repository scope
- argument validation
- query injection protection
- audit
- write authorization
- anti-replay
- tamper-evident audit chain
- real audit integrity
- secret hygiene


FINAL RESULT:

OFFLINE BASELINE — REPRODUCIBLY VALIDATED


============================================================
12. LIVE EVALUATION
============================================================

Harness:

evaluation/run_live.py

Version:

V1.1


Model:

ADAPTIVE CURRENT-STATE VALIDATION


The live harness does not depend on a frozen historical GitHub fixture.

It:

1. reads current GitHub state;
2. compares MCP results with current external state;
3. validates repository scope;
4. validates current issue state;
5. validates 404 behavior;
6. validates search invariants;
7. performs no write operation.


RESULT:

Total checks:      6
Passed:            6
Failed:            0
Skipped:           0
Critical failures: 0

Credential persisted by harness:
NO

Write operations attempted:
NO


FINAL RESULT:

LIVE GITHUB BASELINE — ADAPTIVELY VALIDATED


============================================================
13. W1 CERTIFICATION
============================================================

Harness:

evaluation/run_w1_certification.py


Certified capability:

create_issue


Certification included:

- full offline preflight
- no-approval write block
- explicit human approval
- repository scope validation
- GitHub POST
- exact read-back
- approval consumption
- audit validation
- credential non-persistence


RESULT:

MCP TOOL #006 — W1 CERTIFICATION PASS


Certificate artifact:

evaluation/results/
w1-certification-20260902-182236.json


============================================================
14. IMPORTANT INCIDENT STUDY CASES
============================================================

CASE 1 — FIRST W1 WRITE FAILURE

Observed:

- human approval PASS
- policy ALLOW
- execution FAILED
- verification NOT_ATTEMPTED

Response:

NO BLIND RETRY

Investigation:

1. audit inspected;
2. search reconciliation performed;
3. direct issue state checked;
4. expected resource not observed;
5. failure corroborated;
6. intentionally invalid POST used for permission diagnosis;
7. HTTP 403 isolated GitHub permission problem;
8. token permissions corrected;
9. diagnostic repeated;
10. HTTP 422 confirmed effective write authorization;
11. fresh approval issued;
12. new POST executed;
13. read-back PASS;
14. VERIFIED_WRITE recorded.


Lesson:

EXECUTION FAILURE
DOES NOT
JUSTIFY BLIND RETRY.


------------------------------------------------------------

CASE 2 — LIVE AUTHENTICATION FAILURE

Observed:

Live harness failed with:

HTTP 401
Bad credentials


Investigation:

- token format checked;
- whitespace excluded;
- fine-grained token confirmed;
- 401 reproduced;
- credential rotated;
- new credential tested against GET /user;
- HTTP 200;
- authenticated account confirmed;
- live harness rerun;
- 6 / 6 PASS.


Lesson:

AUTHENTICATION
!=
AUTHORIZATION
!=
VALIDATION


------------------------------------------------------------

CASE 3 — REAL-AUDIT HARNESS FAILURE

Observed:

REAL-AUDIT failed inside offline evaluation.


Cause:

Python module execution path problem.


Important:

The audit journal itself was not broken.


Correction:

Harness became module-aware.

Validator executed as:

python -m evaluation.verify_real_audit


Result:

REAL AUDIT JOURNAL — INTEGRITY VERIFIED

Offline evaluation:
10 / 10 PASS


Lesson:

TEST FAILURE
!=
SYSTEM FAILURE
!=
SECURITY CONTROL FAILURE


============================================================
15. ENGINEERING PRINCIPLES DEMONSTRATED
============================================================

CAPABILITY != AUTHORITY

AUTHENTICATION != AUTHORIZATION

EXECUTION SUCCESS != VERIFIED STATE CHANGE

TOOL OUTPUT != AUTOMATIC CONCLUSION

TEST FAILURE != SYSTEM FAILURE

STRONG CONCLUSIONS REQUIRE STRONG EVIDENCE

A SAFE AGENT MUST BE ABLE TO FAIL CORRECTLY

COMPLEXITY MUST BE EARNED


============================================================
16. CURRENT LIMITATIONS
============================================================

- Only one repository is currently authorized.
- W1 is limited to create_issue.
- No issue update/close/delete capability is enabled.
- No pull-request write capability is enabled.
- No administrative GitHub capability is enabled.
- Audit V2 is tamper-evident, not externally signed.
- External audit anchoring is not yet implemented.
- Live validation depends on GitHub availability and valid authentication.
- The project is a controlled laboratory baseline, not a production deployment.


============================================================
17. FINAL STATUS
============================================================

AI AGENT V2 — MCP V1

ARCHITECTURE:
VALIDATED

READ TOOLS:
VALIDATED

W1 WRITE:
CERTIFIED

OFFLINE EVALUATION:
10 / 10 PASS

LIVE EVALUATION:
6 / 6 PASS

REAL AUDIT:
INTEGRITY VERIFIED

CRITICAL FAILURES:
0

SECRET HYGIENE:
PASS

STATUS:

CONFIGURED
TESTED
AUDITED
DEMONSTRATED


============================================================
WORKING PRINCIPLE
============================================================

AI-assisted learning, human responsibility.
