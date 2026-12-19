package cg

import rego.v1

p := input.policy
readers := {"database.read", "http.get", "filesystem.read"}
restricted(f) if f.requires
restricted(f) if f.tool in p.approval

result(f) := "DENY" if f.failure != null

else := "DENY" if not f.tool in p.allow

else := "DENY" if f.tool in p.deny

else := "DENY" if f.resource in p.blocked

else := "DENY" if f.size > p.max_size

else := "DENY" if {
	not f.tool in readers
	f.label > object.get(p.clearance, f.resource, 0)
}

else := "REQUIRE_APPROVAL" if {
	restricted(f)
	not f.approved
}

else := "ALLOW"

outcomes := [result(f) | some f in input.facts]
