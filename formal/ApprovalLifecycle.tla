--------------------- MODULE ApprovalLifecycle ----------------------
EXTENDS Naturals, FiniteSets

CONSTANT Workers
VARIABLES state, policy, bound, waiting, winners
vars == <<state, policy, bound, waiting, winners>>
Open == {"pending","approved"}
Final == {"rejected","cancelled","invalidated","expired","consumed"}

Init ==
    /\ state = "absent" /\ policy = 0 /\ bound = 0
    /\ waiting = Workers /\ winners = {}

Change(before, after) ==
    /\ state \in before
    /\ state' = after
    /\ UNCHANGED <<policy, bound, waiting, winners>>

Request ==
    /\ state = "absent"
    /\ state' = "pending" /\ bound' = policy
    /\ UNCHANGED <<policy, waiting, winners>>

Resolve ==
    \E actor \in {"agent","reviewer"}, decision \in {"approved","rejected"} :
        /\ actor = "reviewer"
        /\ Change({"pending"}, decision)

Rotate ==
    /\ policy = 0 /\ policy' = 1
    /\ state' = IF state \in Open THEN "invalidated" ELSE state
    /\ UNCHANGED <<bound, waiting, winners>>

Consume(w, action) ==
    /\ w \in waiting
    /\ waiting' = waiting \ {w}
    /\ UNCHANGED <<policy, bound>>
    /\ IF state = "approved" /\ bound = policy /\ action = "intended"
       THEN /\ winners' = winners \cup {[worker |-> w, digest |-> action]}
            /\ state' = "consumed"
       ELSE UNCHANGED <<state,winners>>

Expire == Change(Open, "expired")
Next ==
    \/ Request \/ Resolve \/ Rotate \/ Expire
    \/ Change({"pending"}, "cancelled")
    \/ \E w \in Workers, a \in {"intended","unrelated"} : Consume(w,a)
    \/ UNCHANGED vars

\* Fair expiry abstracts advancing time and an eventual status check.
Spec == Init /\ [][Next]_vars /\ WF_vars(Expire)
SingleUse == Cardinality(winners) = IF state = "consumed" THEN 1 ELSE 0
Bound == \A r \in winners : r.digest = "intended"
Current == state \in Open => bound = policy
ValidStep ==
    /\ (state \in Final => state' = state)
    /\ (winners' # winners => state = "approved" /\ policy = bound)
    /\ (state' = "approved" => state \in Open)
Safety == [][ValidStep]_vars
EventuallyClosed == (state \in Open) ~> (state \in Final)
=====================================================================
