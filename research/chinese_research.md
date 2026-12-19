# Chinese and Asian sources

Checked on 19 December 2026. Queries included 智能体安全, 工具调用安全, 最小权限原则, 运行时权限控制, 提示注入防御, 信息流控制, 数据来源追踪, 多智能体访问控制 and English equivalents. Summaries below are English interpretations. Institutions come from the published affiliation or host, never an inference from a name. This combines academic and engineering material, with overlapping papers counted once in the arXiv inventory.

## Technical sources

| Source | What the authors or publisher describe | Consequence for tests |
| --- | --- | --- |
| [Fudan Systems Software and Security Lab · AgentGuard](https://security.fudan.edu.cn/news/content/2026-09-29-002/) | Controls include tool review, human approval and auditing, with credential withdrawal and resource cleanup on retirement. | Include decommissioning in lifecycle tests. This description alone does not verify the implementation. |
| [Alibaba Cloud · MCP 权限控制](https://help.aliyun.com/zh/agentcore/mcp-permission-control) | Workspace rules can restrict callable tools for agents or users. Under the access-control mode, missing rules leave no permission. An open mode also exists. | Include tool-list controls as a meaningful baseline and declare which mode is active. |
| [Shanghai Jiao Tong University and Ant Group · Act4U-Bench](https://news.sjtu.edu.cn/zhxw/20261216/228592.html) | The announcement treats an agent operating system as a system to evaluate in its own right. | Distinguish model behavior from infrastructure behavior. No scores reproduced. |
| [ZTE · 全生命周期智能体防护体系与关键技术研究](https://zxtx.cbpt.cnki.net/portal/journal/portal/client/paper/7cc51f2e0e8aa6e42f84b7161e296d23) | The public CNKI journal abstract describes lifecycle controls including isolation, runtime defense, dynamic flow controls and evaluation. | Compare these control layers separately. This was abstract access only. |
| [Tencent Cloud · 新建连接器](https://cloud.tencent.com/document/product/1759/115873) | Describes custom connectors linking internal and third-party systems over MCP. | Distinguish transport integration from permission to perform a particular operation. |
| [Tsinghua coauthor · residual authority](paper_notes/2609.33910.md) | Studies the effects of authority retained across tasks. | Compare a fresh grant to a previously valid one. |
| [Zhejiang University and Rutgers · ASB](paper_notes/2410.02644.md) | Combines different channels of agent manipulation. | Distinguish memory inputs from current tool outputs. |
| [BUPT and UC Santa Barbara · MSB](paper_notes/2510.15994.md) | Evaluates MCP tool definitions and interactions. | Treat metadata as untrusted. |
| [HKUST, Georgia Tech and CMU · tool-use proposal](paper_notes/2601.08012.md) | Proposes structured trust and confidentiality annotations. | Validate trusted label origins. |
| [Southern University of Science and Technology · ActGov](paper_notes/2609.24446.md) | Checks context records against workflow rules. | Exercise missing and unsupported fields. |
| [Xidian University · PGVR](paper_notes/2612.15113.md) | Examines unauthorized reuse of values in shared history. | Keep principals isolated even after access changes. |
| [A*STAR, Nanjing University and University of Hong Kong · TAP](paper_notes/2612.19882.md) | Uses formal guards in an agent harness. | State exactly what the proof covers. |
| [National University of Singapore and UC collaborators · Progent](paper_notes/2504.11703.md) | Checks whether policy changes expand privileges. | Flag newly permitted calls for review. |

## Context and search limits

- [Peking University campus security discussion](https://ocac.pku.edu.cn/wxdt/xwdt/accef03ec8b74f4a871a501488d6a62b.htm) covers access closure and data portability. [Zhejiang University governance commentary](https://bcds.zju.edu.cn/2026/0915/c84892a3203067/page.htm) discusses AI in operational systems. Both offer institutional context.
- [ByteDance's security introduction](https://security.bytedance.com/techs/llm-security-introduction-to-large-language-model-application-security) covers foundations of LLM application security. [Huawei's publication index](https://www.huawei.com/cn/publications/huaweitech/202601) lists agent-oriented network articles. Neither establishes a specific authorization mechanism.
- [Gitee endpoint documentation](https://gitee.com/lilongyang/xiaozhi-esp32-server/blob/main/docs/mcp-endpoint-integration.md) and [ModelScope's Agent-SafetyBench listing](https://www.modelscope.cn/papers/2412.14470/summary) provided discovery links. Limited page content prevented independent assessment. The [CSDN community overview](https://gitcode.csdn.net/69defe8b0a2f6a37c59fcba7.html) discusses tool risks and the [Zhihu article](https://zhuanlan.zhihu.com/p/2027864350782682844) discusses sandboxing and code execution. No performance claim relies on either.
- The [Baidu article](https://cloud.baidu.com/article/10055112) and [HKUST portal entry](https://researchportal.hkust.edu.hk/en/publications/red-teaming-coding-agents-from-a-tool-invocation-perspective-an-e/) could not be read directly. USTC and Chinese Academy of Sciences searches did not establish comparable original work here. These are search limits only.
- The October revision history matters. The [Agenra paper](paper_notes/2608.22868.md) appeared under an older title in search. We used versioned metadata for the bibliography. For [HCP](paper_notes/2606.29073.md), the title page verifies SymbolicLight Research. We did not independently verify the geographic attribution in the project brief.
