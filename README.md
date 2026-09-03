# AI Agent V2 — MCP Governance & Security Lab

AI Agent V2 is a controlled MCP-based agent architecture for safe tool use, explicit authorization, evidence-based validation, auditability, and bounded capability growth.

> **AI-assisted learning, human responsibility.**

## Status

**MCP V1 — VALIDATED**

- Architecture: **VALIDATED**
- Read tools: **VALIDATED**
- W1 create_issue: **CERTIFIED**
- Offline evaluation: **10/10 PASS**
- Live adaptive evaluation: **6/6 PASS**
- Real audit: **INTEGRITY VERIFIED**
- Critical failures: **0**
- Secret hygiene: **PASS**

## Core Principles

- CAPABILITY != AUTHORITY
- AUTHENTICATION != AUTHORIZATION
- EXECUTION SUCCESS != VERIFIED STATE CHANGE
- TOOL OUTPUT != AUTOMATIC CONCLUSION
- TEST FAILURE != SYSTEM FAILURE

## Project

- Source and evaluation framework: ai-agent-v2/
- Technical report: docs/AI_Agent_V2_MCP_V1_Final_Report.pdf
- Detailed demonstration: ai-agent-v2/MCP_V1_FINAL_DEMONSTRATION.md

## W1 Controls

The certified create_issue capability requires repository scope validation, fresh human approval, single-use authorization, anti-replay protection, mandatory audit, GitHub execution, and independent read-back verification.

## Audit

The project includes a tamper-evident SHA-256 audit chain with legacy-audit anchoring, modification/deletion detection, real-journal integrity validation, and secret hygiene checks.

## Evaluation

- Offline harness: **10/10 PASS**
- Live adaptive harness: **6/6 PASS**
- Critical failures: **0**
- Write operations during live baseline: **NO**

## Current Scope

- One authorized GitHub repository
- One certified reversible W1 write capability
- No issue delete/close/update capability
- No pull-request or administrative write capability
- Controlled educational and research laboratory; not a production deployment

## Final State

**Configured. Tested. Audited. Demonstrated.**

**AI Agent V2 — MCP V1: VALIDATED**
