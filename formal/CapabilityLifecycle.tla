---------------------- MODULE CapabilityLifecycle ----------------------
EXTENDS Naturals, FiniteSets

CONSTANTS Workers, Budget
Grants == {"root", "child"}
Resources == {"a", "b", "outside"}
Terminal == {"expired", "revoked"}

VARIABLES phase, scope, remaining, usedBy, waiting, served
vars == <<phase, scope, remaining, usedBy, waiting, served>>

Init ==
    /\ phase = [g \in Grants |-> "absent"]
    /\ scope = [g \in Grants |-> {}]
    /\ remaining = Budget
    /\ usedBy = {}
    /\ waiting = Workers
    /\ served = {}

Issue(g, ids) ==
    /\ phase[g] = "absent"
    /\ IF g = "root" THEN ids = {"a", "b"}
       ELSE phase["root"] = "live" /\ ids \subseteq scope["root"] /\ ids # {}
    /\ phase' = [phase EXCEPT ![g] = "live"]
    /\ scope' = [scope EXCEPT ![g] = ids]
    /\ UNCHANGED <<remaining, usedBy, waiting, served>>

End(g, why) ==
    /\ phase[g] = "live"
    /\ phase' = [phase EXCEPT ![g] = why]
    /\ UNCHANGED <<scope, remaining, usedBy, waiting, served>>

\* One serialized point for check + charge, including the parent budget.
Attempt(w, g, tenant, id) ==
    /\ w \in waiting
    /\ waiting' = waiting \ {w}
    /\ UNCHANGED <<phase, scope>>
    /\ IF /\ phase["root"] = "live" /\ phase[g] = "live"
          /\ tenant = 1 /\ id \in scope[g] /\ remaining > 0
          /\ (g = "root" \/ usedBy = {})
       THEN /\ remaining' = remaining - 1
            /\ usedBy' = IF g = "root" THEN usedBy ELSE {w}
            /\ served' = served \cup {[who |-> w, grant |-> g, tid |-> tenant, rid |-> id]}
       ELSE UNCHANGED <<remaining, usedBy, served>>

Next ==
    \/ \E g \in Grants :
          \/ \E ids \in SUBSET Resources : Issue(g, ids)
          \/ \E why \in Terminal : End(g, why)
    \/ \E w \in Workers, g \in Grants, tenant \in 1..2, id \in Resources :
          Attempt(w, g, tenant, id)
    \/ UNCHANGED vars

Spec == Init /\ [][Next]_vars

NoExpansion == scope["child"] \subseteq scope["root"]
Isolated == \A r \in served : r.tid = 1 /\ r.rid \in scope[r.grant]
Accounting ==
    /\ remaining \in 0..Budget
    /\ remaining + Cardinality(served) = Budget
    /\ Cardinality({r \in served : r.grant = "child"}) = Cardinality(usedBy)
    /\ Cardinality(usedBy) <= 1
    /\ Cardinality({r.who : r \in served}) = Cardinality(served)
ValidDispatch ==
    \A r \in (served' \ served) :
        /\ phase["root"] = "live" /\ phase[r.grant] = "live"
        /\ r.who \in waiting /\ remaining > 0
        /\ r.rid \in scope["root"] /\ r.rid \in scope[r.grant]
NoResurrection ==
    \A g \in Grants : phase[g] \in Terminal => phase'[g] = phase[g]
Safety == [][ValidDispatch /\ NoResurrection]_vars
=======================================================================
