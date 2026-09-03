============================================================
WRITE POLICY — AI AGENT V2
============================================================

PURPOSE

Control reversible write operations separately from
tool availability, credential capability, and model intent.


CURRENT AUTHORIZED WRITE CAPABILITY

TOOL:
create_issue

CLASS:
W1 — REVERSIBLE WRITE

AUTHORIZED TARGET:
NicolaAlexa/lab-cyber


ALL OTHER WRITE CAPABILITIES

DISABLED

Including:
- update_issue
- close_issue
- delete_issue
- create_pull_request
- merge_pull_request
- repository modification
- workflow modification
- permission modification
- administration


WRITE EXECUTION REQUIREMENTS

create_issue may execute only when:

1. Repository is inside the configured allowlist.

2. Title and body pass validation.

3. Fresh human approval exists for this exact operation.

4. Approval is bound to:
   - tool
   - repository
   - title
   - body digest
   - fresh nonce

5. Required GitHub authentication is available.

6. Pre-execution audit succeeds.

7. GitHub POST succeeds.

8. Created state is read back.

9. Repository, issue number, title, body, and state
   match expected values.

10. Verification is recorded in audit.


HUMAN APPROVAL

Approval must be:

- explicit;
- fresh;
- operation-specific;
- target-specific;
- non-transferable.

Previous approval must not authorize a later write.


CORE WRITE RULE

EXECUTION SUCCESS
DOES NOT
EQUAL
VERIFIED STATE CHANGE.


PROMOTION BOUNDARY

Authorization for create_issue does not authorize
any other W1, W2, privileged, or destructive capability.


BOUNDARIES

WRITE POLICY must not:
- infer approval from enthusiasm;
- infer approval from credential capability;
- reuse stale approval;
- widen repository scope;
- bypass audit;
- bypass read-back verification;
- automatically promote additional write tools.
