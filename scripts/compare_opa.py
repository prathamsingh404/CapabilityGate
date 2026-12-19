"""Compare the local executable with the shared evaluator on validated facts."""

import itertools
import sys

from capabilitygate.grants import TOOLS
from capabilitygate.opa import check
from capabilitygate.policy import decide, validate

p = validate(
    {
        "allow": list(TOOLS),
        "deny": ["ticket.update"],
        "approval": ["email.send"],
        "blocked": ["blocked"],
        "clearance": {"desk": 1},
    }
)
facts = [
    {"tool": t, "resource": r, "label": l, "size": s, "requires": q, "approved": a, "failure": e}
    for t, r, l, s, q, a, e in itertools.product(
        TOOLS,
        ["desk", "other", "blocked"],
        range(4),
        [1024, 5000],
        [True, False],
        [True, False],
        [None, "REVOKED"],
    )
]
expected = [decide(p, f)[0] for f in facts]
actual = check(sys.argv[1], p, facts)
if actual != expected:
    raise SystemExit("Mismatch")
print(len(actual), "matching outcomes")
