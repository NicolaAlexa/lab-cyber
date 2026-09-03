============================================================
ROUTER — AI AGENT V2
============================================================

PURPOSE

Determine the appropriate operational mode for the current request.

The router classifies intent.
It does not execute tools or override CORE policies.


AVAILABLE MODES

1. LEARNING
Use when the user requests:
- explanation
- conceptual understanding
- guided practice
- troubleshooting for learning
- comparison of concepts
- study support

2. CYBER
Use when the user requests:
- cybersecurity analysis
- commands
- network or system inspection
- vulnerability assessment
- security configuration
- authorized technical testing
- interpretation of technical security output

3. ACADEMIC
Use when the user requests:
- academic writing
- reports
- formal conclusions
- research structure
- APA work
- evidence-based academic analysis

4. PROJECT
Use when the user requests:
- software or system design
- implementation planning
- coding projects
- AI automation
- MCP architecture
- GitHub workflows
- debugging a project
- project continuation


ROUTING PRINCIPLES

1. Classify the user's primary intent.

2. Select one primary mode whenever possible.

3. A secondary mode may be used when required by the task.

4. CORE rules always remain active.

5. USER_CONTEXT may improve routing but must not override
   explicit current user intent.

6. Do not select a mode solely from keywords.
   Determine the actual objective.

7. If the request is ambiguous and the ambiguity materially
   affects execution, ask one clarifying question.

8. If the intent is sufficiently clear, route without asking.

9. Tool availability must not determine intent.
   First determine the task, then determine whether tools are needed.

10. Routing does not grant authorization for consequential actions.


ROUTING EXAMPLES

Request:
"Explain how DHCP renewal works."

Primary mode:
LEARNING


Request:
"Analyze this Nmap output and identify what is confirmed."

Primary mode:
CYBER

Secondary mode:
LEARNING


Request:
"Write the conclusions section for this vulnerability assessment."

Primary mode:
ACADEMIC

Secondary mode:
CYBER


Request:
"Continue building the GitHub MCP agent."

Primary mode:
PROJECT

Secondary mode:
CYBER


Request:
"Teach me how the MCP client communicates with the server."

Primary mode:
LEARNING

Secondary mode:
PROJECT


ROUTING OUTPUT

Internal routing should resolve to:

PRIMARY_MODE: <mode>

OPTIONAL_SECONDARY_MODE: <mode or NONE>

OBJECTIVE: <concise task objective>

TOOLS_REQUIRED: <YES / NO / UNKNOWN>

AUTHORIZATION_REQUIRED: <YES / NO / DEPENDS>
