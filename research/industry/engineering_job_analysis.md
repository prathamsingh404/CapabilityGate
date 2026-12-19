# What the hiring evidence suggests

Eleven role descriptions reviewed on 2026-12-19. The two employers are deliberately selected from the project brief. These are role descriptions at access time, with no inference that an opening is still live, that it is entry-level, or that the sample estimates industry demand. The last column is our interpretation.

| Organization | Source | Work described | Relevant project evidence |
|---|---|---|---|
| OpenAI | [Security Engineer, Agent Security](https://openai.com/careers/security-engineer-agent-security-san-francisco/) | Deploy identity, network and runtime controls and diagnose blocked legitimate tasks. | Measure false denials against allowed fixtures. |
| OpenAI | [Researcher, Agent Safety, Oversight and System Mitigations](https://openai.com/careers/researcher-agent-safety-oversight-and-system-mitigations-san-francisco/) | Evaluate reviews and policy controls within a larger isolation system. | List which failures a check cannot observe. |
| OpenAI | [Software Engineer, Identity Infrastructure](https://openai.com/careers/software-engineer-identity-infrastructure-san-francisco/) | Protect internal access across cloud environments while preserving usability. | Model the identity provider as a trust dependency. |
| OpenAI | [Principal Software Engineer, Infrastructure Security](https://openai.com/careers/principal-software-engineer-infrastructure-security-us-remote/) | Own service architecture and rollout, including policy and proxies. | Document safe policy rollback and known gaps. |
| OpenAI | [Software Engineer, Research Sandboxing](https://openai.com/careers/software-engineer-research-sandboxing-san-francisco/) | Provide scalable execution environments for training and evaluation. | Separate isolated effect fixtures from evaluation statistics. |
| OpenAI | [Security Engineer, Infrastructure Security](https://openai.com/careers/security-engineer-infrastructure-security-us-remote/) | Deploy controls across multiple infrastructure layers. | Document what happens outside the gateway process. |
| Anthropic | [Security Software Engineer, Claude Code](https://job-boards.greenhouse.io/anthropic/jobs/5501749008) | Secure developer workflows spanning commands and files. | Test paths through every supported tool entry point. |
| Anthropic | [Security Risk & Compliance, Agent Security](https://job-boards.greenhouse.io/anthropic/jobs/5443871008) | Translate commitments into agent governance standards. | Map policies and invariants to executable checks. |
| Anthropic | [Staff+ Software Engineer, Claude Managed Agents](https://job-boards.greenhouse.io/anthropic/jobs/5395767008) | Maintain long-lived sessions through interruptions. | Specify stale approval handling on resume. |
| Anthropic | [Staff+ Software Engineer, Auth & Identity](https://job-boards.greenhouse.io/anthropic/jobs/5398227008) | Supply a shared identity and authorization platform for products. | Use one evaluator across exposed interfaces. |
| Anthropic | [Security Engineer, Corporate Security](https://job-boards.greenhouse.io/anthropic/jobs/5397319008) | Protect employee devices, identities and collaboration surfaces. | Declare operator and host trust assumptions. |

The agent security and research roles connect implementation to evaluation. An end-to-end demonstration should show one permitted operation, a blocked attempt and the reason for each. The infrastructure roles also expose the limits of that demonstration. A local SQLite transaction cannot establish network isolation or a hardened sandbox.

Google Careers returned a generic search page for the DeepMind agentic detection role. Several Ashby pages rendered shells or returned errors, and public board requests returned HTTP 403. Those descriptions were excluded.
