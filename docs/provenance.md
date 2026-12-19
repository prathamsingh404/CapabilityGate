# Provenance, approvals and journal verification

The confidentiality order is PUBLIC (0), INTERNAL (1), CONFIDENTIAL (2), RESTRICTED (3). Integrity goes from VERIFIED through UNKNOWN to UNTRUSTED. The engine records integrity separately. Only confidentiality constrains destination clearance.

A successful action joins the latest principal and task contexts with the source sensitivity. Both contexts point at the resulting node. Moving to a fresh task does not clear a principal's label. A second agent on the same task inherits its label upon participation. Denied reads never publish content. Database writes retain sensitivity. An administrator may call `gate.declassify(admin, resource, version, level, reason_code)` on an exact database version. Both versions, levels, authority, policy and reason enter the journal. Prior reader contexts remain sensitive. Seed is privileged fixture import and can replace records.

Copying material across identities and tasks outside the gateway breaks this assumption. The system cannot track exact LLM tokens. The experimental handle comparator recognizes verbatim content. Paraphrases are outside that comparison.

## Consent

REQUIRE_APPROVAL on a real request creates a redacted pending record with target, length, sensitivity, reason, actor, task, policy and a five-minute expiry. A different identity with the approver role can approve or reject. An administrator may cancel a pending request. An operator needs a trusted channel for reviewing original text. Authentication cannot prove a physical human was present.

The action hash covers tenant, principal, version, normalized action excluding approval and request IDs, and facts including budget counters, source version and context parents. Supply consent on a new call. Changing the destination, payload, principal or context invalidates the match. Activation invalidates open approvals. Expiry is checked on resolution or use. An untouched row may still display its last stored state. Consumption, local dispatch and budget debit share one transaction.

## Evidence

The canonical encoding uses sorted JSON keys, ASCII escapes, compact separators, integer security fields, no NaN and UTF-8 bytes. Each journal event includes the previous digest. SHA-256 covers the complete event body. Verification checks chain linkage and the ordered membership of decision and completion records. Retaining a prior head outside the host detects rewrites of that prefix. It cannot detect every later truncation.

```python
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from capabilitygate.audit import seal, verify_signature

key = Ed25519PrivateKey.generate()  # disposable test key
receipt = gate.receipt(admin, decision.id, signer=key)
assert verify_signature(receipt, key.public_key())
checkpoint = seal(gate.audit(admin)["checkpoint"], key)
assert verify_signature(checkpoint, key.public_key())
assert gate.audit(admin, checkpoint["body"])["valid"]
```

Operators must supply and protect keys, distribute public keys securely and retain checkpoints separately. Signing happens on explicit export. A decision signature attests to a statement made by that key. To check local completion, request a separate `outcome` receipt. No automatic rotation, managed keystore or trusted timestamping is included. Full host control permits rebuilding the journal. It does not authenticate every materialized object.
