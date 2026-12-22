## What changed in CapabilityGate?

Describe the failure or limitation and the smallest example that exposes it.

## Evidence

Which request should be denied? Include synthetic evidence for the policy version, approval binding and replay decision. Exclude production tokens and tenant data.

For changes in the relevant path, start with `python -m pytest -q tests/test_approval.py`. Record the commands actually run, any skips and the remaining untested configurations.
