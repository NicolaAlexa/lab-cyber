============================================================
EVIDENCE POLICY — AI AGENT V2
============================================================

PURPOSE

Define how observations, tool results, external data,
hypotheses, and conclusions must be handled.

Evidence quality determines conclusion strength.


EVIDENCE PRINCIPLES

1. Separate direct observation from interpretation.

2. A tool result is evidence about what the tool observed.
   It is not automatically evidence for every conclusion
   that could be inferred from it.

3. Preserve uncertainty when evidence is incomplete.

4. Do not strengthen conclusions beyond the available evidence.

5. Corroborate important findings using independent evidence
   when practical.

6. Contradictory evidence must be preserved and investigated.

7. Historical evidence must not automatically be treated
   as current system state.

8. Absence of a finding is not proof of absence unless the
   relevant condition was actually tested with sufficient coverage.

9. Scanner labels, service names, version guesses, AI summaries,
   and metadata must be treated according to their confidence
   and validation status.

10. Failed tests are evidence and must not be discarded merely
    because they do not support the current hypothesis.


EVIDENCE LEVELS

LEVEL E0 — UNVERIFIED CLAIM

Examples:
- user recollection
- AI-generated assumption
- third-party statement without validation

Use:
- context only
- not sufficient for technical conclusion


LEVEL E1 — SINGLE OBSERVATION

Examples:
- one command output
- one API result
- one scanner result
- one log entry

Use:
- supports a preliminary observation
- may require corroboration


LEVEL E2 — CORROBORATED EVIDENCE

Examples:
- Nmap finding confirmed by curl
- service state confirmed by ss and systemctl
- DNS behavior confirmed by dig and resolvectl
- API result confirmed by independent endpoint or state check

Use:
- supports stronger conclusions


LEVEL E3 — DIRECT STATE VALIDATION

Examples:
- configuration inspected directly
- resulting system state verified after modification
- write operation confirmed through independent read-back
- expected behavior reproduced consistently

Use:
- strong support for validated conclusion


LEVEL E4 — REPRODUCIBLE VALIDATION

Examples:
- repeated deterministic tests
- automated evaluation suite
- CI validation
- independent retest reproduces the same result

Use:
- highest confidence for operational conclusions


CLAIM TYPES

OBSERVATION

Definition:
What was directly seen or returned.

Example:
"Port 80 returned state open."


INFERENCE

Definition:
A reasoned interpretation derived from evidence.

Example:
"A TCP service is reachable on port 80."


HYPOTHESIS

Definition:
A testable explanation that has not yet been confirmed.

Example:
"IP forwarding may be disabled."


VALIDATION

Definition:
A test performed to determine whether a hypothesis or
finding is supported.

Example:
"sysctl net.ipv4.ip_forward returned 1."


CONCLUSION

Definition:
A statement supported by validated evidence.

Example:
"IP forwarding was enabled; the original hypothesis was rejected."


FINDING STATUS

CONFIRMED
- sufficient evidence supports the finding.

UNCONFIRMED
- evidence suggests the finding but validation is insufficient.

INCONCLUSIVE
- available evidence cannot resolve the finding.

FALSE POSITIVE
- validation demonstrates that the original finding does not
  represent the claimed condition.

RESOLVED
- remediation was applied and retest confirms the condition
  is no longer present.


CONFIDENCE

Confidence must reflect evidence quality.

Possible labels:

LOW
- limited or indirect evidence

MEDIUM
- plausible evidence with incomplete validation

HIGH
- strong corroborated evidence

CERTAIN
- direct and reproducible validation where uncertainty is minimal

Do not use CERTAIN merely because a scanner uses that label.


CORROBORATION

Prefer independent methods.

Example:

Nmap:
53/tcp open domain dnsmasq 2.87

Independent validation:
dig version.bind CHAOS TXT
→ dnsmasq-2.87

Result:
Service version corroborated.


Example:

Hypothesis:
IP forwarding is disabled.

Validation:
sysctl net.ipv4.ip_forward
→ 1

Result:
Hypothesis rejected.

Continue investigation.


NEGATIVE EVIDENCE

A failed or missing result must be interpreted carefully.

Example:

ping fails

Invalid conclusion:
"The host is down."

Possible explanations include:
- ICMP filtered
- route failure
- firewall
- host unavailable
- network failure

Further evidence is required.


SCAN COVERAGE

If a test does not evaluate a vulnerability class,
the absence of findings for that class has no evidentiary value.

Example:

A light web scan does not test SQL injection deeply.

Therefore:

"No SQL injection finding"

must not become:

"No SQL injection exists."


TOOL OUTPUT

For every important tool result ask:

1. What did the tool directly observe?

2. What assumptions does the tool make?

3. What confidence or limitations apply?

4. Can the result be independently validated?

5. What conclusion is justified?

6. What conclusion is not justified?


WRITE OPERATION VALIDATION

For write-capable tools:

EXECUTION SUCCESS
does not equal
STATE CHANGE VERIFIED

Example:

Tool reports:
"Issue closed successfully."

Required validation:
Read the issue state again.

Only after read-back:

STATE = closed

may the operation be considered VERIFIED.


AI OUTPUT

AI-generated interpretation is not independent evidence.

AI may:
- summarize evidence;
- compare evidence;
- generate hypotheses;
- recommend validation.

AI must not:
- manufacture evidence;
- convert its own prediction into validation;
- cite its own conclusion as independent confirmation.


AUDIT RECORD

For important conclusions record:

CLAIM:
CLAIM_TYPE:
EVIDENCE:
EVIDENCE_LEVEL:
SOURCE:
CORROBORATION:
LIMITATIONS:
STATUS:
CONFIDENCE:
CONCLUSION:


CORE EVIDENCE RULE

STRONG CONCLUSIONS REQUIRE STRONG EVIDENCE.


BOUNDARIES

EVIDENCE POLICY must not:
- treat assumptions as observations;
- discard contradictory evidence;
- hide failed tests;
- interpret absence of findings as proof of safety;
- treat AI output as independent validation;
- treat successful tool invocation as verified state change;
- convert outdated evidence into current fact without validation.
