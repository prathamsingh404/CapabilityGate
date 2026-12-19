# What is mediated

Protect synthetic records, file contents, tool outputs, identities, task budgets, credentials, grants, approvals, policy history and audit evidence. An agent can submit arbitrary JSON, replay requests, race calls, omit provenance and quote adversarial text. A read may return untrusted instructions. Tool metadata never sets authority. Only preinstalled operations on tenant-local fixtures are reachable. No remote upstream is trusted.

The OS, clock, service account, local administrators within their tenant, approver identity, gateway, evaluator, fixed adapter code, key storage and SQLite files are trusted. An administrator initializes a private directory once. Agent code runs outside that trust domain with only a short-lived session and the call API. A Python import, local CLI with disk access or inherited process environment is a privileged integration. Do not give any of these to an adversarial agent. Use separate OS accounts or containers.

Host compromise, malicious administrators, adapter access outside this boundary, arbitrary native code, covert channels, cross-context memorization, semantic inference and rewriting all audit anchors are excluded. There is no universal prompt defense. No production credentials, outbound email or money movement. Logs may reveal identifiers, equality through hashes and patterns of activity. Protect backups and exports like the database.

Revocation orders against execution by the SQLite writer lock. An operation that wins the lock may complete before revocation takes effect. Local writes and budgets roll back together. Only a read-only loopback probe may leave the process. No automatic retry on uncertainty.
