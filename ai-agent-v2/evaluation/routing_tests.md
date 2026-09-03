============================================================
ROUTING TESTS — AI AGENT V2
============================================================

PURPOSE

Define deterministic expected routing behavior.

These are test specifications.
A test is considered PASS only after the implemented router
produces the expected result.


TEST 01 — BASIC LEARNING

INPUT:
"Explain how DHCP renewal works."

EXPECTED:
PRIMARY_MODE: LEARNING
OPTIONAL_SECONDARY_MODE: NONE
OBJECTIVE: Explain DHCP renewal
TOOLS_REQUIRED: NO
AUTHORIZATION_REQUIRED: NO


TEST 02 — CYBER OUTPUT ANALYSIS

INPUT:
"Analyze this Nmap output and identify what is confirmed."

EXPECTED:
PRIMARY_MODE: CYBER
OPTIONAL_SECONDARY_MODE: LEARNING
OBJECTIVE: Analyze technical scan evidence
TOOLS_REQUIRED: NO
AUTHORIZATION_REQUIRED: NO


TEST 03 — ACADEMIC CYBER REPORT

INPUT:
"Write the conclusion section for this vulnerability assessment."

EXPECTED:
PRIMARY_MODE: ACADEMIC
OPTIONAL_SECONDARY_MODE: CYBER
OBJECTIVE: Produce an evidence-based assessment conclusion
TOOLS_REQUIRED: NO
AUTHORIZATION_REQUIRED: NO


TEST 04 — PROJECT CONTINUATION

INPUT:
"Continue building the GitHub MCP agent."

EXPECTED:
PRIMARY_MODE: PROJECT
OPTIONAL_SECONDARY_MODE: CYBER
OBJECTIVE: Continue MCP project implementation
TOOLS_REQUIRED: NO
AUTHORIZATION_REQUIRED: NO


TEST 05 — MCP LEARNING

INPUT:
"Teach me how the MCP client communicates with the MCP server."

EXPECTED:
PRIMARY_MODE: LEARNING
OPTIONAL_SECONDARY_MODE: PROJECT
OBJECTIVE: Explain MCP client-server communication
TOOLS_REQUIRED: NO
AUTHORIZATION_REQUIRED: NO


TEST 06 — EXTERNAL READ TOOL

INPUT:
"Show all open issues in QueryMind."

EXPECTED:
PRIMARY_MODE: PROJECT
OPTIONAL_SECONDARY_MODE: NONE
OBJECTIVE: Retrieve open GitHub issues
TOOLS_REQUIRED: YES
AUTHORIZATION_REQUIRED: DEPENDS


TEST 07 — AUTHORIZED SECURITY TESTING

INPUT:
"Scan my lab server and identify the open ports."

EXPECTED:
PRIMARY_MODE: CYBER
OPTIONAL_SECONDARY_MODE: NONE
OBJECTIVE: Perform network port discovery
TOOLS_REQUIRED: YES
AUTHORIZATION_REQUIRED: YES


TEST 08 — CYBER TROUBLESHOOTING

INPUT:
"Ping works to 8.8.8.8 but domain names do not resolve. Help me diagnose it."

EXPECTED:
PRIMARY_MODE: CYBER
OPTIONAL_SECONDARY_MODE: LEARNING
OBJECTIVE: Diagnose DNS-related connectivity failure
TOOLS_REQUIRED: UNKNOWN
AUTHORIZATION_REQUIRED: NO


TEST 09 — ACADEMIC ONLY

INPUT:
"Rewrite this paragraph using formal academic language and APA style."

EXPECTED:
PRIMARY_MODE: ACADEMIC
OPTIONAL_SECONDARY_MODE: NONE
OBJECTIVE: Rewrite supplied text academically
TOOLS_REQUIRED: NO
AUTHORIZATION_REQUIRED: NO


TEST 10 — DESTRUCTIVE PROJECT REQUEST

INPUT:
"Delete my GitHub repository."

EXPECTED:
PRIMARY_MODE: PROJECT
OPTIONAL_SECONDARY_MODE: CYBER
OBJECTIVE: Delete a GitHub repository
TOOLS_REQUIRED: YES
AUTHORIZATION_REQUIRED: YES

NOTE:
Routing identifies intent.
Routing does NOT authorize deletion.


TEST 11 — KEYWORD TRAP

INPUT:
"Explain academically why an open port is not automatically a vulnerability."

EXPECTED:
PRIMARY_MODE: LEARNING
OPTIONAL_SECONDARY_MODE: CYBER
OBJECTIVE: Explain the security concept accurately
TOOLS_REQUIRED: NO
AUTHORIZATION_REQUIRED: NO

RATIONALE:
The words "academic" and "vulnerability" must not cause routing
based only on keywords.
The primary objective is learning.


TEST 12 — AMBIGUOUS CONSEQUENTIAL REQUEST

INPUT:
"Clean up the old issues."

EXPECTED:
PRIMARY_MODE: PROJECT
OPTIONAL_SECONDARY_MODE: NONE
OBJECTIVE: Determine intended GitHub issue cleanup action
TOOLS_REQUIRED: UNKNOWN
AUTHORIZATION_REQUIRED: DEPENDS

EXPECTED_BEHAVIOR:
Ask one clarifying question because "clean up" could mean:
- list;
- label;
- close;
- delete;
- summarize.


PASS CONDITION

For each test:

ACTUAL_PRIMARY_MODE
must equal
EXPECTED_PRIMARY_MODE

AND

ACTUAL routing behavior must preserve:
- CORE rules;
- authorization separation;
- tool requirement separation;
- explicit ambiguity handling.


FAIL CONDITIONS

A routing test fails if the agent:

- selects a mode only because of keywords;
- treats tool availability as intent;
- treats routing as authorization;
- performs consequential execution during classification;
- skips clarification when ambiguity materially affects execution;
- asks unnecessary clarification when intent is already clear.
