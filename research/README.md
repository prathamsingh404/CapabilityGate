# Reading the evidence

The [inventory](paper_inventory.csv) indexes **122** unique arXiv submissions screened on 19 December 2026. The [source records](sources.jsonl) include authors and dated versions. The [bibliography](bibliography.bib) covers the **25** entries with [paper notes](paper_notes/). Other documentary sources appear inline in the reviews. No paper results were independently reproduced as part of the literature review. Separate runtime experiments have their own evidence.

## Method

1. Search for agent authorization, least privilege, delegation, policy compliance, MCP, information flow, prompt injection, replay, auditability and benchmark validity. Deduplicate by arXiv ID. Use the Atom API for full abstracts, authors, title, first submission and latest version. An arXiv date denotes submission, not necessarily venue publication.
2. Mechanically rank topics on the full abstract by counts of case-insensitive word stems. The top three nonzero groups appear in the CSV. Authority covers access control, permissions and delegation. Flow includes privacy, taint and provenance. Policy includes governance and enforcement. Protocol includes MCP and tool poisoning. Other groups track evaluation, evidence, injection and formal reasoning. Check titles and excerpts for relevance. Five peripheral results are marked excluded. This was a targeted scan, with no claim of exhaustive retrieval, human dual coding or independent quality scoring.
3. Select 25 for closer reading. Inspect relevant PDF sections such as the title page, model, evaluation, discussion and limits where available. The notes summarize what the authors report and distinguish design implications. This is a targeted section review. Full replication, exhaustive extraction of all author-stated caveats, hardware minima and review status across all venues remain open. A paper URL indicates access only. Paper reuse rights are unspecified here.
4. Check implementation links against public GitHub metadata when identified. A repository license is the GitHub-detected identifier. Do not infer rights to third-party data, model weights or hosted services.

## Recheck

Run `uv run --no-project --python 3.12 python research/verify_inventory.py` from the project root. Optionally add `--online` for two public Atom requests (only the recorded IDs are sent). The checks cover record correspondence, note links and bibliography inclusion. A successful metadata check cannot certify an interpretation.

## Checkpoint CG-R00

**Objective and requirements** · Sections 3, 4, 37. Inventory and versioned academic references.

**Files and sources** · CSV, JSONL, BibTeX, paper notes, verifier and this index. Sources are linked in each record.

**Implementation and tests** · Retrieved arXiv Atom records, read selected PDF sections and checked repository metadata. Ran `uv run --no-project --python 3.12 python research/verify_inventory.py --online`.

**Observed results** · 122 unique records, 25 linked notes and bibliography entries. arXiv confirmed titles, authors and abstract presence for all 122 IDs.

**Security review** · Read public documents as untrusted text. No paper repository code was executed. No PDF, private files, credentials or account details are included.

**Status and next action** · PARTIAL. Reproduction and comprehensive artifact verification remain open. Next synthesize overlap, Asian references and engineering limits.

## Checkpoint CG-R01

**Objective and requirements** · Sections 3–6 and 37. Check overlap and document uncertainty.

**Files and sources** · [Literature synthesis](literature_review.md), [citation map](citation_network.md), [Asian research](chinese_research.md), [repository ledger](artifacts.md), [scope](research_gaps.md), [research log](../RESEARCH_LOG.md). The linked sources include arXiv papers, proceedings, vendor documentation and repository files.

**Implementation and tests** · Checked links among the new local documents with PowerShell Test-Path, inspected the Git diff and reran the offline inventory verifier.

**Results and security** · No missing local targets, 122 unique records and 25 notes. Eleven repository samples were examined without executing their code. The scope distinguishes historical replay from enforcement and model evaluation.

**Status and next action** · PARTIAL. Sparse archival coverage, unavailable pages and incomplete reproduction limit comparisons. Revisit these gaps before making claims of novelty.
