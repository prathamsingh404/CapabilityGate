# Possible external contributions

Drafts only. No issue, assignment, pull request or communication has been made. Recheck maintainer instructions before sharing any material. These proposals describe work to perform and make no claim of an unresolved defect.

## ToolHive policy example

A permitted tool call can resolve more objects in the backend than the request names. [ToolHive already documents this boundary](https://github.com/stacklok/toolhive/blob/main/docs/authz.md). A small tutorial could show two local documents, one linked to the other, a single-resource rule, and a read-only adapter that independently scopes its results. Show the selected resource and observed output fields separately. Add a negative case for the other document and run both against the same synthetic fixture. Keep policy syntax and server API unchanged. The example needs updates whenever the documented Cedar context changes.

[Issue 4769](https://github.com/stacklok/toolhive/issues/4769) concerns parent relationships on resource entities. It is adjacent context, with no claim that it requests this tutorial. [ToolHive contribution rules](https://github.com/stacklok/toolhive/blob/main/CONTRIBUTING.md) recommend discussion of new work first and require DCO sign-off. Confirm interest and ownership before implementation.

## MCP Python SDK documentation fixture

[MCP discussion 234](https://github.com/modelcontextprotocol/modelcontextprotocol/discussions/234) illustrates confusion between user identity and tool access. A documentation-only example could distinguish failed authentication from a valid principal denied access to a synthetic resource. Exercise two callers with the SDK's supported transport, verify that a forbidden request never reaches the fixture, and check that the admitted request returns only the selected value. Document which layer owns the denial. Avoid extending the wire protocol or importing CapabilityGate into the SDK. Maintenance consists of keeping the example aligned with the supported SDK branch and running the fixture in CI.

The discussion is outside the SDK issue tracker. [SDK contribution rules](https://github.com/modelcontextprotocol/python-sdk/blob/main/CONTRIBUTING.md) require a qualifying linked open issue and maintainer assignment or a help-wanted label for outside PRs. Prepare a minimal example and verify demand before proposing a change.
