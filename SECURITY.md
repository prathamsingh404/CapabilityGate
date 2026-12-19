# Security reporting

CapabilityGate 0.1 is an experimental local reference for synthetic tools. It has had internal review. There is no production security certification or supported multi-user deployment. Keep the trusted host, fixture tree, tokens, audit exports and backups private.

Use the repository's Security tab to submit a private vulnerability report if available. If that route is unavailable, open an issue requesting a private channel without disclosing the details. Include a commit, operating system, expected invariant and minimal synthetic failing test once a private channel exists. Never submit credentials, confidential data or customer traces.

## Deployment boundary

Run on IPv4 loopback as a dedicated OS user. Keep agent code outside that account. Never let an agent choose the database, executable, policy file, environment, working directory or signing key. Plain HTTP is for trusted local transport only. Protect the launcher, broker and process list. Restrict direct access to the service files. Use disposable tenants. See [threat model](docs/threat_model.md) and [known issues](KNOWN_ISSUES.md).
