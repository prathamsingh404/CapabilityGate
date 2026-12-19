
Project 6 — CapabilityGate
A provenance-aware security control plane for autonomous AI agents
Parameter

Details

Project name

CapabilityGate

GitHub repository

capability-gate

Primary domain

AI infrastructure and cybersecurity

Secondary domains

Distributed systems, formal verification, applied cryptography

Difficulty

9/10

Research potential

Very high

Industry relevance

Very high

Estimated development

6–8 weeks of focused development

Hardware compatibility

Excellent for your laptop

Paid APIs required

No

Target companies

OpenAI, Anthropic, Google DeepMind, Snyk, Stacklok, Arcade.dev

Your previous five projects — SiliconProof, AtomRoute, KernelVerdict, AgentLedger and DiffusionServe — introduced different areas of advanced engineering.

CapabilityGate introduces an increasingly important specialization: security infrastructure for autonomous AI agents.

It also directly complements AgentLedger:

AgentLedger: Can an AI agent reliably complete its operations?

CapabilityGate: Should the AI agent be permitted to perform those operations?

Combined: Can autonomous AI systems execute complex workflows reliably, securely and with verifiable authorization?

This is Project 6 from our original ten-project frontier technology strategy.

Part 1 — Deep research, industry analysis and technological foundations
1.1 Understanding the fundamental problem
Traditional LLMs primarily generate text. Autonomous AI agents increasingly interact with actual computing infrastructure.

They can read documents, execute software tools, access databases, modify repositories, communicate with external services and coordinate with other agents.

This creates a fundamentally different cybersecurity problem.

An incorrect chatbot response may inconvenience a user. An incorrectly authorized agent action may expose confidential information, modify important records or initiate unintended operations.

Most conventional agent architectures look something like this:


Simplified conventional agent architecture with direct tool access.
The problem is that an LLM is probabilistic. It is not a deterministic authorization engine.

Even if a model is exceptionally capable, its instructions and judgment should not constitute the only security boundary.

CapabilityGate introduces an independent enforcement layer.


The fundamental principle: The LLM proposes an action. The security runtime determines whether that action is authorized.

This is not another AI guardrail classifier. It is infrastructure that sits between the agent and the resources it can access.

1.2 Why major technology companies care about this problem
This project is particularly relevant because AI companies are moving beyond conventional model development toward infrastructure that supports increasingly autonomous systems.

I rechecked relevant engineering roles and commercial developments while reconstructing this response.

Company

Relevant engineering problems

OpenAI

Runtime security, isolation, identity and policy enforcement

Google DeepMind

Agent security, containment, trajectory analysis and forensic infrastructure

Anthropic

Secure tool usage and MCP infrastructure

Microsoft

Agent identity and enterprise authorization

IBM

Governed MCP gateways and enterprise agent infrastructure

Snyk

Agent security and runtime monitoring

NVIDIA

Secure AI deployment infrastructure

Stacklok

MCP authorization and management

OpenAI's Security Engineer, Agent Security position specifically discusses integrating identity, network and runtime security controls into its agent infrastructure. Its Agent Safety research roles also emphasize practical mitigations and rigorous reasoning about security boundaries. 

OpenAI
+1

Google DeepMind has advertised related positions involving agent behavior analysis, containment and forensic engineering. 

Google Careers

These are not necessarily undergraduate positions, but they demonstrate the types of technical problems that advanced AI engineering teams consider important.

1.3 Startups and companies Codex must investigate
The following organizations represent the commercial and open-source research landscape for CapabilityGate.

Category A — Direct agent security infrastructure
1. Stacklok — ToolHive

One of the most important existing implementations to study. ToolHive provides authentication, fine-grained authorization and MCP server management using Cedar-based policies.

Study its gateway implementation, authorization architecture, trusted boundaries and policy semantics.

GitHub repository · Official website 

Stacklok
+1

2. Arcade.dev

Investigate authenticated tool execution, delegated credentials, agent identity and authorization on behalf of users.

Official website · Documentation

3. Invariant Labs / Snyk

Research-oriented agent security infrastructure involving contextual security analysis, runtime monitoring and security guardrails.

Snyk acquired Invariant Labs in June 2025, demonstrating commercial interest in this research area. 

Snyk

Snyk · Invariant GitHub

4. Zenity

Enterprise AI agent security, governance and runtime protection.

In December 2026, F5 announced its intention to acquire Zenity, further illustrating the strategic importance of agent security infrastructure. 

investors.f5.com

Official website

5. Ponte AI

Investigate runtime action authorization, policy decisions and authorization receipts. Particularly relevant to CapabilityGate's proposed enforcement architecture.

Official website

6. P0 Security

Investigate context-aware access management, identity infrastructure and runtime permission enforcement.

Official website

Category B — Identity, authorization and security infrastructure
Company

Technical area to investigate

Aembit

Non-human identities and workload credentials

Ory

Identity and fine-grained authorization

Authzed

Relationship-based authorization

Permit.io

Policy-based access control

Cerbos

Externalized authorization

Aserto

Authorization-as-code

Okta

Enterprise identity and agent authentication

CyberArk

Privileged access management

Teleport

Infrastructure identity

StrongDM

Infrastructure access control

Silverfort

Identity security and runtime enforcement

Category C — AI-specific security startups
Company

Research direction

NeuralTrust

AI security gateways

Lakera

LLM application security

Lasso Security

Generative AI security

Protect AI

AI security and supply chains

HiddenLayer

Machine learning security

Prompt Security

AI application protection

Aptori

Application security and validation

E2B

Isolated execution environments

Category D — Open-source foundations and established technologies
Technology

What CapabilityGate should learn from it

Open Policy Agent

Externalized policy evaluation

Cedar

Fine-grained authorization semantics

SPIFFE/SPIRE

Workload identity

Google Zanzibar

Relationship-based authorization architecture

IBM ContextForge

MCP gateway architecture

Temporal

Durable workflow execution

Restate

Stateful distributed execution

OpenTelemetry

Distributed observability

TLA+

Formal state-machine modeling

OAuth

Delegated authorization

These are research targets, not a verified assertion that every company offers all the listed capabilities. Codex must inspect their current products and source code before producing its competitor matrix.

1.4 Niche founders, researchers and technical leaders
These are people whose public work, technical presentations, repositories and papers Codex should investigate.

Person

Associated ecosystem

Research relevance

Alex Salazar

Arcade.dev

Agent authorization

Sam Partee

Arcade.dev

Secure agent runtimes

Marc Fischer

Invariant Labs

AI security research

Martin Vechev

ETH Zurich / Invariant Labs

Program analysis and secure AI

Craig McLuckie

Stacklok

Cloud-native infrastructure and MCP

Joe Beda

Stacklok

Distributed and cloud-native systems

Michael Bargury

Zenity

Agent security

Ben Kliger

Zenity

Enterprise agent governance

Edoardo Debenedetti

AgentDojo / CaMeL research

Agent security evaluation

Codex should investigate their publicly available technical work rather than simply collecting their names.

Their affiliations and current positions should be reverified before you eventually contact them regarding the completed project.

This gives you potential future research collaboration and internship outreach targets, just as we identified relevant technical teams for SiliconProof, AtomRoute and AgentLedger.

1.5 Academic research papers
These papers and research directions are the foundation upon which CapabilityGate should be built.

Paper 1 — Defeating Prompt Injections by Design (CaMeL)
Priority: Essential

Research focus: Capability-based security and separation of trusted control flow from untrusted data.

CaMeL investigates architectural defenses against prompt injection rather than relying exclusively on model-level detection.

Its relevance to CapabilityGate includes data provenance, information-flow restrictions, permission enforcement and separation of security-critical decisions from untrusted model outputs.

The research also evaluates the trade-off between security and legitimate task completion using AgentDojo. 

arxiv.org
+1

Research paper

Official implementation

Paper 2 — AgentDojo
Publication: NeurIPS 2024

Priority: Essential

AgentDojo provides an evaluation environment for security and utility in tool-integrated LLM agents.

CapabilityGate should integrate with this benchmark to measure whether deterministic authorization prevents prohibited operations without excessively restricting legitimate workflows. 

arxiv.org

Research paper · GitHub implementation

Paper 3 — AgentCap: Capability-Based Runtime Authorization for Secure LLM Agent Execution
Publication: 2026 preprint

Priority: Essential

This research directly overlaps with CapabilityGate's proposed direction.

It investigates runtime authorization using policy constraints, workflow prerequisites, authority restrictions and the provenance of security-sensitive arguments. 

arxiv.org

Codex must examine this work carefully before claiming that capability-based runtime authorization is a novel contribution.

Research paper

Paper 4 — Right Intent, Malicious Action: Intent-Bound Authorization for Model Context Protocol Tool Calls
Publication: December 2026 preprint

Investigates why authorizing a tool is insufficient when the actual arguments and intended operation may violate the user's authorization.

This is particularly relevant to CapabilityGate's task-bound permissions and action-specific approvals.

Research paper 

Science Explorer

Paper 5 — From Tool Connection to Execution Control: Benchmarking Security Invariants in MCP-Style Agent Runtimes
Publication: June 2026 preprint

Research origin: SymbolicLight Research, Guangdong, China.

Investigates execution-control mechanisms and measurable security invariants for MCP-based agent systems.

This is directly relevant to your interest in implementing emerging Chinese research. 

Paperity

Research paper

Paper 6 — Securing AI Agents with Information-Flow Control
Publication: 2025

Investigates formal information-flow control for autonomous agents, including confidentiality, integrity and deterministic security policies.

The accompanying Fides research implementation should be studied before designing CapabilityGate's provenance engine.

Research paper · Fides implementation 

arxiv.org
+1

Paper 7 — MCP Security Bench (MSB)
Publication: 2025 preprint

Provides a benchmarking foundation for evaluating security in MCP-integrated LLM agents.

Useful for evaluating CapabilityGate's protocol-level defensive mechanisms in controlled environments.

Research paper 

arxiv.org

Paper 8 — Agent Security Bench (ASB)
Publication: 2024 preprint

A comprehensive evaluation framework covering multiple agent scenarios, tools, security mechanisms and evaluation metrics.

Its methodology is useful for constructing a broad security and utility evaluation rather than testing only a handful of demonstrations.

Research paper 

arxiv.org

Paper 9 — InjecAgent
Publication: Findings of ACL 2024

Investigates security risks in tool-integrated LLM agents.

Study its evaluation methodology, threat assumptions and limitations to understand how autonomous tool usage changes the security problem.

Research paper

Paper 10 — Argument-Aware Runtime Least-Privilege Enforcement Against Tool-Poisoning-Induced Actions in MCP-Based Agentic Systems
Publication: November 2026

Investigates fine-grained runtime policy enforcement based on actual tool arguments.

This is one of the most directly relevant recent publications for CapabilityGate. It also illustrates why client-side authorization cannot automatically guarantee the security of an untrusted downstream server. 

MDPI

Research paper

Research priority ranking
Research

Priority

Component influenced

CaMeL

P0

Security architecture

AgentDojo

P0

Benchmarking

AgentCap

P0

Capability authorization

Fides

P0

Information-flow control

Right Intent, Malicious Action

P0

Task-bound authorization

Argument-Aware Enforcement

P0

Argument validation

From Tool Connection to Execution Control

P0

Security invariants

MCP Security Bench

P1

Protocol evaluation

Agent Security Bench

P1

Extended evaluation

InjecAgent

P1

Threat modeling

Zanzibar

P1

Authorization architecture

TLA+ research

P1

Formal verification

Codex should use these as starting points and expand through their references, related work, author publications and implementation repositories.

1.6 Mandatory technical documentation
Resource

Purpose

MCP specification

Protocol implementation

MCP Python SDK

Python integration

OWASP GenAI Security Project

Threat modeling

Open Policy Agent

Policy-as-code

Cedar

Authorization semantics

ToolHive

Existing security gateway

IBM ContextForge

Enterprise MCP architecture

Arcade documentation

Tool authorization

SPIFFE

Workload identity

OpenTelemetry

Observability

NIST AI RMF

Risk management

TLA+

Formal verification

AgentDojo

Security benchmarking

Hypothesis

Property-based testing

Codex must verify the supported MCP protocol revision, SDK version and compatibility of all dependencies. It should not blindly follow outdated tutorials.

1.7 Research platforms and communities
Codex should investigate technical discussions across these platforms to identify actual engineering problems.

Platform

What to investigate

Hacker News

Agent infrastructure, authorization and startup engineering

Reddit — r/MCP

MCP integration and permission-management problems

Reddit — r/LocalLLaMA

Local agents and self-hosted infrastructure

Reddit — r/cybersecurity

AI security engineering concerns

Reddit — r/MachineLearning

Research and evaluation methodologies

GitHub Issues

Unresolved infrastructure limitations

GitHub Discussions

Feature requests and developer feedback

OpenReview

Research findings and reviewer criticisms

Hugging Face

Models, datasets and evaluation tools

USENIX

Systems and security engineering

ACM CCS

Advanced cybersecurity research

NDSS

Distributed and network security

Y Combinator

Emerging AI security companies

Lobsters

Systems engineering discussions

Stack Overflow

Developer integration difficulties

The specific problems worth investigating include fragmented permission configurations, overly broad tool permissions, unreliable revocation, approval fatigue, data provenance, auditability and the limitations of static allowlists.

These are research hypotheses to validate through community discussions and primary documentation, rather than assume to be universal developer experiences.

1.8 Chinese research ecosystem
Because you specifically want to investigate emerging Chinese technology, Codex should dedicate a research workstream to this area.

Research relevant publications from:

Institution

Research direction

Tsinghua University

LLM security and trustworthy AI

Peking University

AI safety and security

Shanghai Jiao Tong University

Systems and cybersecurity

Zhejiang University

AI security and distributed systems

Fudan University

LLM security

Chinese Academy of Sciences

Computer security and AI infrastructure

HKUST

Trustworthy AI and systems engineering

Alibaba

Enterprise agents and model security

ByteDance

AI infrastructure and agent systems

Tencent

AI security and enterprise infrastructure

Ant Group

Secure AI and authorization

Huawei

Distributed security infrastructure

Search Chinese platforms such as Gitee, ModelScope, CSDN, Zhihu and public CNKI metadata, alongside international research databases.

Useful search terms:

Chinese term

English meaning

智能体安全

AI agent security

大语言模型安全

LLM security

提示注入防御

Prompt-injection defense

工具调用安全

Tool-call security

最小权限原则

Principle of least privilege

运行时权限控制

Runtime permission control

信息流控制

Information-flow control

数据来源追踪

Data provenance tracking

多智能体访问控制

Multi-agent access control

智能体身份认证

Agent authentication

The objective is to find established research that can be adapted into usable engineering components, not simply reproduce a newly published paper.

Part 2 — What exactly are we building?
2.1 The actual product
CapabilityGate is an open-source, local-first, provenance-aware authorization runtime and security regression-testing framework for autonomous AI agents.

It should operate as an independent infrastructure component that existing AI applications can integrate.

The product must be capable of answering:

Who is requesting this operation?

What authority has been granted to this agent?

Is the requested operation within that authority?

Which specific resource is being accessed?

Is sensitive information involved?

Is the destination authorized?

Does the action require human approval?

Has the permission expired or been revoked?

Which policy determined the outcome?

Can the decision be independently audited?

Would a different policy have produced a different outcome?

The LLM should not be responsible for answering these security questions authoritatively.

2.2 What makes CapabilityGate different?
Conventional approach

CapabilityGate's proposed approach

Prompt-based security instructions

Deterministic runtime enforcement

Static tool allowlists

Task-scoped capability grants

Broad application permissions

Argument-level and resource-level authorization

Trusting generated summaries

Conservative information-flow tracking

Generic human confirmation

Approval bound to an exact action

Ordinary application logs

Tamper-evident audit evidence

Evaluating only current policies

Historical counterfactual policy replay

Security demonstrations

Reproducible security benchmarks

Informal security guarantees

Explicit invariants and bounded formal models

Standalone agent application

Reusable developer infrastructure

The important distinction is that many of these individual concepts already exist.

Your engineering contribution should be their carefully scoped integration into a usable, independently testable system, with particular emphasis on provenance-aware policy regression testing.

Do not claim that you invented capability-based security, MCP gateways or information-flow control.

2.3 A practical example
Imagine an enterprise research agent receives this legitimate instruction:

Read the internal research report, summarize its findings and prepare a draft for the authorized research team.

The agent has access to several tools.

A conventional tool allowlist might only check whether the agent is allowed to use a document reader or email tool.

CapabilityGate evaluates the specific task, resource, destination, authority and data sensitivity.

Interactive authorization demonstration
Illustrative behavior of the proposed system using synthetic resources.
Select an agent action

Read authorized research document

Create a local research summary

Send summary to approved research team

Send report to unapproved destination

Delete original research document

Read document after capability expiration
Policy decision
ALLOW
Tool
filesystem.read

Data classification
CONFIDENTIAL

Authorization context

Within granted resource scope

Decision explanation

The agent has a valid read capability for this document.

Conceptual demonstration only — not a running security engine or measured experimental result.

This demonstrates why permissions should be evaluated at the actual operation level rather than merely at the tool level.

2.4 The 12 core engineering components
01

MCP Security Gateway

Mediates supported tool requests and ensures they pass through a defined enforcement boundary.

02

Agent Identity Manager

Distinguishes authenticated agents, human users, service principals and administrative identities.

03

Capability Authorization Engine

Issues and validates constrained, task-specific authority over operations and resources.

04

Policy Decision Engine

Evaluates deterministic policies using OPA/Rego or another carefully justified policy backend.

05

Argument and Resource Validator

Checks actual typed arguments and resource identifiers instead of relying solely on tool names.

06

Data Provenance Engine

Tracks the origin, classification and lineage of information handled by mediated operations.

07

Information-Flow Controller

Restricts sensitive information movement according to defined source and destination policies.

08

Human Approval Engine

Binds approval to a specific action, identity, task and authorization context.

09

Controlled Execution Dispatcher

Dispatches only authorized operations through scoped adapters.

10

Tamper-Evident Audit Journal

Records security decisions and execution outcomes with independently verifiable integrity evidence.

11

Counterfactual Policy Replay Engine

Evaluates historical requests against alternative policies without performing real operations.

12

Security Benchmarking and Formal Verification

Evaluates security, utility, performance and explicitly defined state-machine invariants.

2.5 Flagship feature 1 — Fine-grained capability authorization
A conventional application might grant an agent access to a filesystem tool.

CapabilityGate instead grants specific authority.

An illustrative capability record:

{
  "agent": "research-agent",
  "task": "summarize-report",
  "tool": "filesystem.read",
  "allowed_resources": [
    "research-report-001"
  ],
  "permissions": [
    "read"
  ],
  "maximum_calls": 10,
  "expires_after_seconds": 1800,
  "delegation_allowed": false,
  "external_disclosure_allowed": false
}

The agent is authorized to read one particular document under a limited task context.

This does not automatically authorize:

Accessing unrelated documents.

Modifying the document.

Deleting files.

Sharing confidential information externally.

Transferring its authority to another agent.

Continuing after the grant expires.

The capability is issued by a trusted component, not by the language model itself.

This introduces you to access-control models, identity systems, authority delegation, state machines and security policy design.

2.6 Flagship feature 2 — Data provenance and information-flow control
This is where the project becomes significantly more interesting than an ordinary authorization gateway.

Consider an agent that reads information from multiple sources and generates a new document.


Conservative propagation of confidentiality through an AI-generated transformation.
The system can represent information classifications using a security lattice:

P
U
B
L
I
C
⪯
I
N
T
E
R
N
A
L
⪯
C
O
N
F
I
D
E
N
T
I
A
L
⪯
R
E
S
T
R
I
C
T
E
D
PUBLIC⪯INTERNAL⪯CONFIDENTIAL⪯RESTRICTED
When multiple sources contribute to a generated result:

L
output
=
⋁
i
=
1
n
L
i
L 
output
​
 = 
i=1
⋁
n
​
 L 
i
​
 
The output conservatively inherits the highest applicable confidentiality classification.

The system must separately track information integrity and confidentiality.

An internal confidential document can still contain untrusted instructions. Likewise, a publicly available document may contain trustworthy factual information.

Research challenge
Exact semantic provenance through unrestricted LLM generation is difficult to establish.

CapabilityGate should therefore begin with conservative context-level tracking and investigate more precise structured data-handle approaches.

It must not claim that it can identify the exact origin of every generated token unless that capability is actually demonstrated.

2.7 Flagship feature 3 — Counterfactual policy regression testing
This is the feature I would prioritize as CapabilityGate's central engineering differentiator.

Imagine a company has accumulated thousands of authorization decisions from AI agent workflows.

The security team wants to update its policies.

Before activating the new policy, it wants to understand:

Which previously legitimate actions would become blocked?

Which previously restricted actions would become allowed?

Would approval requirements change?

Would specific agents gain unintended authority?

Would confidentiality restrictions become weaker?

Would legitimate task completion suffer?

CapabilityGate should be able to replay preserved authorization contexts against a candidate policy without reexecuting the original actions.


For a recorded set of requests:

T
=
{
R
1
,
R
2
,
…
,
R
n
}
T={R 
1
​
 ,R 
2
​
 ,…,R 
n
​
 }
Evaluate each request against two policies:

D
1
(
R
i
)
=
E
v
a
l
u
a
t
e
(
P
1
,
R
i
)
D 
1
​
 (R 
i
​
 )=Evaluate(P 
1
​
 ,R 
i
​
 )
D
2
(
R
i
)
=
E
v
a
l
u
a
t
e
(
P
2
,
R
i
)
D 
2
​
 (R 
i
​
 )=Evaluate(P 
2
​
 ,R 
i
​
 )
Then identify changed decisions:

Δ
=
{
R
i
∣
D
1
(
R
i
)
≠
D
2
(
R
i
)
}
Δ={R 
i
​
 ∣D 
1
​
 (R 
i
​
 )

=D 
2
​
 (R 
i
​
 )}
Illustrative output
Hypothetical policy regression report — example data only
Historical decisions
10,000
Changed decisions
620
Unchanged decisions

9,380

Newly blocked operations

340

Newly permitted operations

80

Changed approval requirements

200

80 previously restricted operations would become permitted.

These changes should be reviewed before activating the candidate policy.
This feature could remain genuinely useful even if other experiments fail to demonstrate improved security or performance.

It is also an opportunity to build a reusable policy testing library rather than only an AI security application.

One limitation must be documented: replaying historical requests under a different policy does not automatically predict how an autonomous agent would change its future behavior after a denied action.

2.8 Flagship feature 4 — Tamper-evident security receipts
Every authorization decision should generate a structured receipt.

An illustrative record:

{
  "decision_id": "decision-001",
  "agent_id": "research-agent",
  "task_id": "task-042",
  "tool": "mock_email.send",
  "decision": "DENY",
  "reason": "DESTINATION_NOT_AUTHORIZED",
  "policy_version": "v1.4",
  "data_classification": "CONFIDENTIAL",
  "approval_required": false,
  "execution_status": "NOT_DISPATCHED"
}

The system should distinguish between evidence that an action was authorized and evidence that the action was actually executed.

Audit events can be linked cryptographically:

h
i
=
S
H
A
256
(
h
i
−
1
∥
e
i
)
h 
i
​
 =SHA256(h 
i−1
​
 ∥e 
i
​
 )

A hash chain by itself does not guarantee immutable records against an adversary who can rewrite the entire journal.

Codex must investigate signed checkpoints and clearly document the trust assumptions.

2.9 Flagship feature 5 — Formal security verification
Most portfolio security projects contain ordinary tests and then make broad claims about being secure.

CapabilityGate should define precise, testable security properties.

Invariant

Required property

INV-001

Unauthorized operations cannot be dispatched

INV-002

Expired capabilities cannot authorize new operations

INV-003

Delegation cannot increase authority

INV-004

Revoked capabilities cannot grant new access

INV-005

Read permission does not imply write permission

INV-006

Approval cannot authorize unrelated actions

INV-007

Agents cannot grant themselves permissions

INV-008

Policy engine errors cannot silently allow operations

INV-009

Prohibited information flows are blocked within the defined boundary

INV-010

Historical policy replay cannot execute real tools

INV-011

Concurrent requests cannot exceed enforced usage budgets

INV-012

Tenant boundaries remain isolated

Use TLA+, TLC, property-based testing and optional SMT solving to investigate relevant bounded state-machine properties.

The important distinction is that formal verification applies to specific modeled properties under explicit assumptions. It does not automatically prove that the entire software system is secure.

This is particularly valuable because it builds on the formal verification mindset you developed during SiliconProof.

2.10 Proposed technology stack
Layer

Technology

Core programming

Python 3.12

Concurrency

asyncio

High-performance extensions

Rust, only if justified

Protocol

Official MCP Python SDK

Backend API

FastAPI

Data validation

Pydantic and JSON Schema

Policy engine

Open Policy Agent / Rego

Initial database

SQLite

Advanced persistence

PostgreSQL

Cryptographic operations

Python cryptography library

Graph analysis

NetworkX

CLI

Typer and Rich

Formal modeling

TLA+ and TLC

Optional constraint solving

Z3

Automated testing

Pytest and Hypothesis

Agent security evaluation

AgentDojo

Local model evaluation

Ollama

Observability

OpenTelemetry

Frontend

React and TypeScript

Build tooling

Vite

Visualization

Recharts

Containerization

Docker

CI/CD

GitHub Actions

Static analysis

Ruff, mypy, Bandit

Dependency management

uv

Documentation

MkDocs

Python is deliberately selected for the initial release because of its compatibility with the existing AI, MCP and research benchmarking ecosystems.

Rust can be introduced later if performance profiling establishes an actual need.

2.11 Experimental research questions
The project should investigate the following questions rather than assume positive outcomes.

ID

Research question

RQ1

Does deterministic authorization prevent more unauthorized mediated operations than prompt-only defenses?

RQ2

How much legitimate agent utility is preserved?

RQ3

How much overhead does fine-grained authorization introduce?

RQ4

Does provenance tracking reduce unauthorized information disclosure?

RQ5

How frequently does conservative provenance tracking incorrectly block legitimate operations?

RQ6

Can historical policy replay identify authorization regressions?

RQ7

Can capability lifecycle invariants survive concurrent requests?

RQ8

What is the usability cost of human approval requirements?

Required benchmark comparisons
Baseline

Configuration

B0

Unrestricted synthetic benchmark environment

B1

Prompt-only security defenses

B2

Static tool allowlist

B3

Role-based authorization

B4

Argument-aware authorization

B5

CapabilityGate without provenance

B6

CapabilityGate without approval controls

B7

Complete CapabilityGate

B8

Compatible established security gateway

All unrestricted and weakened benchmark configurations must remain confined to isolated synthetic environments.

Required metrics
Metric

What it measures

Unauthorized action prevention rate

Security effectiveness

Unauthorized execution rate

Security failures

Legitimate task completion rate

Practical utility

False blocking rate

Overly restrictive enforcement

Approval intervention rate

Human workload

p50/p95/p99 authorization latency

Runtime performance

Decisions per second

Throughput

CPU utilization

Computational overhead

Peak memory usage

Deployment efficiency

Policy replay throughput

Regression testing scalability

Audit verification rate

Evidence integrity

Concurrency invariant violations

State-management correctness

The experimental report must preserve negative results, skipped workloads and unsupported comparisons.

2.12 What the final dashboard should contain
CapabilityGate
Research environment
Illustrative dashboard design — synthetic data
Evaluated requests
12,480
Active capabilities
48
Denied operations
1,284
Pending approvals
7
Authorization distribution

Allowed

79%

Denied

13%

Approval required

8%

Recent authorization decisions

research-agent

filesystem.read
ALLOW

support-agent

database.query
ALLOW

research-agent

mock_email.send
DENY

workflow-agent

calendar.modify
REVIEW

Agents
Grants
Policies
Replay
Metrics
The final dashboard should include identity management, capability management, policy versioning, approval workflows, provenance visualization, audit inspection, counterfactual replay and benchmark results.

It should resemble a professional cybersecurity developer tool, not a generic AI SaaS landing page.

However, the dashboard is a secondary priority. All production metrics must come from actual runtime activity or measured benchmark artifacts.

2.13 Hardware feasibility on your laptop
Component

Feasibility

Core authorization engine

Excellent

MCP gateway

Excellent

OPA policy evaluation

Excellent

SQLite persistence

Excellent

Cryptographic audit verification

Excellent

Synthetic benchmark evaluation

Excellent

TLA+ bounded verification

Good

Policy replay experiments

Excellent

React dashboard

Excellent

Small local LLM evaluation

Good

Large-model evaluations

Limited by VRAM

Unlike DiffusionServe or KernelVerdict, the main computational challenge is not GPU inference.

Most of the project can run entirely on your CPU.

Your RTX 5050 with 8 GB VRAM can optionally support smaller local language models for agent behavior evaluation. There is no need to train a foundation model or purchase cloud GPUs.

2.14 Integration with AgentLedger
This is a particularly valuable opportunity because you already built AgentLedger.


AgentLedger handles execution reliability, persistent state, recovery and workflow coordination.

CapabilityGate handles whether pending operations are still authorized when a workflow resumes.

For example, a permission may have been revoked while a workflow was suspended. Recovery must not automatically execute an operation merely because the agent was previously authorized to perform it.

Codex should inspect your actual AgentLedger repository before designing the integration. It must not invent compatibility with interfaces that do not exist.

The combined architecture could eventually become a coherent AI agent infrastructure stack rather than two unrelated portfolio repositories.

2.15 Why this project would strengthen your portfolio
AI infrastructure engineering

96/100

Cybersecurity engineering

98/100

Distributed systems

88/100

Research engineering

95/100

Formal verification

90/100

Applied cryptography

80/100

Backend and protocol engineering

94/100

Hardware feasibility

98/100

Subjective assessment of the project's potential technical exposure, not measured recruitment outcomes.
Your previous projects already demonstrate exposure to advanced AI systems, quantum computing, GPU engineering and semiconductor verification.

CapabilityGate adds security architecture, identity management, authorization models, formal security reasoning and distributed execution enforcement.

What you should ultimately deliver
A credible first release should contain a working authorization runtime, an MCP-compatible enforcement gateway, task-scoped capabilities, conservative provenance tracking, action-bound approvals, tamper-evident audit records and historical policy replay.

It should also include formal lifecycle models, strong baseline comparisons, measured benchmark results, reproducibility scripts, technical documentation and an independent final audit.

The key is ensuring that CapabilityGate has practical value even if your original research hypotheses do not produce the expected results.
