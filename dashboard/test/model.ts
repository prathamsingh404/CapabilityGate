import assert from "node:assert/strict";
import test from "node:test";
import { decisions, distribution, grantState } from "../src/model.ts";
test("A permit does not imply an execution receipt", () => {
  const d = {
    decision: [
      { id: "1", outcome: "ALLOW" },
      { id: "2", outcome: "DENY" },
      { id: "3", outcome: "ALLOW" },
    ],
    outcome: [{ decision: "3", execution: "FAILED" }],
  };
  assert.deepEqual(
    decisions(d).map((r) => r.execution),
    ["FAILED", "Not dispatched", "No receipt"],
  );
  assert.deepEqual(distribution(d.decision), [
    { name: "ALLOW", value: 2 },
    { name: "DENY", value: 1 },
  ]);
});
test("Grant status includes parents, expiry and malformed chains", () => {
  const g = { id: "1", expires: 100, parent: "2" },
    p = { id: "2", expires: 10 };
  const d = { principal: [], grant: [g, p] };
  assert.equal(grantState(g, d, 9), "Active");
  assert.equal(grantState(g, d, 10), "Ancestor expired");
  assert.equal(grantState(g, d, 100), "Expired");
  assert.equal(grantState(g, { ...d, grant: [g] }, 1), "Unknown");
  assert.equal(
    grantState(g, { ...d, grant: [g, { ...p, parent: g.id }] }, 1),
    "Unknown",
  );
});
