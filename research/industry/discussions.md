# Engineering questions from public discussions

Reviewed 2026-12-19. Each link identifies an opened thread, screened for the question raised. The engineering checks are our interpretation. An issue may have been resolved. These are qualitative leads, without claims about prevalence or version-specific defects. A Lobsters thread on agent isolation could not be opened and is excluded.

| Venue | Topic | Candidate check |
|---|---|---|
| Hacker News | [Production MCP usage](https://news.ycombinator.com/item?id=49548600) | Record which transport and deployment each result covers. |
| MCP discussion | [Tool permission specification](https://github.com/modelcontextprotocol/modelcontextprotocol/discussions/2498) | Define permissions for individual calls even if the tool catalog is static. |
| MCP discussion | [Multi-tenant server clients](https://github.com/modelcontextprotocol/modelcontextprotocol/discussions/193) | Avoid process-global user identity on shared servers. |
| MCP discussion | [Signed work contracts and execution receipts](https://github.com/modelcontextprotocol/modelcontextprotocol/discussions/3215) | Report authorization and effect evidence separately. |
| MCP discussion | [Finality before execution](https://github.com/modelcontextprotocol/modelcontextprotocol/discussions/3236) | Name the point after which cancellation cannot undo dispatch. |
| MCP discussion | [Multiple users and OAuth scopes](https://github.com/modelcontextprotocol/modelcontextprotocol/discussions/234) | Treat a request to declare scopes as a proposal until standardized. |
| OpenAI Agents SDK issue | [Trace segmentation across approval](https://github.com/openai/openai-agents-python/issues/2540) | Link pending and resumed calls using durable identifiers. |
| ToolHive issue | [Metadata in filtered lists](https://github.com/stacklok/toolhive/issues/6708) | Check protocol fields as well as item visibility. |
| ToolHive issue | [Parent of a resource entity](https://github.com/stacklok/toolhive/issues/4769) | Namespace resources by the issuing server. |
| ToolHive issue | [Filtering upstreams by group](https://github.com/stacklok/toolhive/issues/6675) | Distinguish discovery from runtime use. |
| OPA issue | [Why a decision was made](https://github.com/open-policy-agent/opa/issues/2755) | Retain stable rule and reason identifiers. |
| OPA issue | [Sensitive log masking defaults](https://github.com/open-policy-agent/opa/issues/1781) | Test log redaction on denied calls too. |
| Stack Overflow | [Bearer header with SSE](https://stackoverflow.com/questions/79556268/mcp-python-sdk-how-to-authorise-a-client-with-bearer-header-with-sse) | Test authentication over the specific transport exposed. |
| Stack Overflow | [OAuth expectations across clients](https://stackoverflow.com/questions/79808966/claude-desktop-mcp-can-the-client-open-an-authorization-url-and-accept-a-toke) | Document supported handshakes. |
| r/cybersecurity | [Interruption of a live agent](https://www.reddit.com/r/cybersecurity/comments/1tgmowd/most_ai_agent_governance_playbooks_still_assume/) | Separate stopping new work from settling old work. |
| r/cybersecurity | [Reconstruction of prior authorization](https://www.reddit.com/r/cybersecurity/comments/1y455xk/your_ai_agent_just_did_something_it_shouldnt_have/) | Keep policy digests and capability context. |
| r/cybersecurity | [Approval enforcement in a harness](https://www.reddit.com/r/AskNetsec/comments/1yjr21b/joint_agentic_ai_guidance_asd_cisa_nsa_says/) | Bind approval below the language layer. |
| r/MCP | [Visibility of tools](https://www.reddit.com/r/mcp/comments/1wzsqwh/does_hiding_an_mcp_tool_actually_protect_it/) | Run a negative test against a known tool name. |
| r/MCP | [Centralizing MCP permissions](https://www.reddit.com/r/mcp/comments/1rhavm1/anyone_else_building_a_centralized_mcp_gateway_to/) | Identify remaining direct paths to providers. |
| r/MCPservers | [Sufficiency of tool permissions](https://www.reddit.com/r/MCPservers/comments/1xarlr5/mcp_server_security_are_tool_permissions_enough/) | Scope allowed calls by destination. |
| r/LocalLLaMA | [Local operating system permissions](https://www.reddit.com/r/LocalLLaMA/comments/1ynzdw0/local_ai_security/) | Document the account boundary and its limitations. |
| r/LocalLLaMA | [Where code execution fits](https://www.reddit.com/r/LocalLLaMA/comments/1vesntb/replacing_tools_with_code_use_for_agents/) | Exclude unrestricted code execution from the synthetic tools. |
| Reddit | [Single-seed evaluation corrections](https://www.reddit.com/r/learnmachinelearning/comments/1uikdke/don_the_cost_of_single_seed_evaluations_a_worked/) | Publish trial counts and uncertainty. |
