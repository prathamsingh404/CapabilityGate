export type Entity = { id: string; [key: string]: unknown };
export type Grant = Entity & {
  subject: string;
  task: string;
  revoked: boolean;
  start: number;
  expires: number;
  calls: number;
  max_calls: number;
  used: number;
  max_bytes: number;
  parent?: string;
};
export type Decision = Entity & {
  time: number;
  actor: string;
  outcome: string;
  reason: string;
  snapshot?: { tool: string; resource: string; task: string } | null;
};
export type Node = Entity & {
  tool: string;
  resource: string;
  label: number;
  parents: string[];
};
export type Data = {
  principal: (Entity & {
    tenant: string;
    name: string;
    role: string;
    suspended: boolean;
  })[];
  decision: Decision[];
  grant: Grant[];
  approval: (Entity & { state: string; expires: number })[];
  policy: (Entity & { active: boolean; valid: boolean; rules: object })[];
  lineage: Node[];
  outcome: (Entity & { decision: string; execution: string })[];
  registry: Entity[];
  audit: { valid: boolean; events: Entity[]; checkpoint?: object };
  benchmark: Record<string, unknown> | null;
};
export type Report = {
  rows: Entity[];
  total: number;
  changed: number;
  newly_permitted: number;
  newly_blocked: number;
  unreplayable: number;
  errors: number;
  trace: string;
  candidate: string;
  seconds: number;
};

export const labels = ["Public", "Internal", "Confidential", "Restricted"];

export function grantState(g: Grant, d: Data, now: number) {
  const seen = new Set();
  let current: Grant | undefined = g;
  while (current) {
    if (seen.has(current.id)) return "Unknown";
    seen.add(current.id);
    const state = current.revoked
      ? "Revoked"
      : current.expires <= now
        ? "Expired"
        : current.start > now
          ? "Scheduled"
          : current.calls >= current.max_calls
            ? "Spent"
            : d.principal.find((p) => p.id === current?.subject)?.suspended
              ? "Suspended"
              : null;
    if (state)
      return current.id === g.id ? state : "Ancestor " + state.toLowerCase();
    if (!current.parent) return "Active";
    const parent: string = current.parent;
    current = d.grant.find((p) => p.id === parent);
  }
  return "Unknown";
}

export function decisions(d: Data) {
  const executions = new Map(d.outcome.map((e) => [e.decision, e.execution]));
  return d.decision
    .map((r) => ({
      ...r,
      tool: r.snapshot?.tool,
      resource: r.snapshot?.resource,
      task: r.snapshot?.task,
      execution:
        executions.get(r.id) ??
        (r.evaluate
          ? "Evaluation"
          : r.outcome === "ALLOW"
            ? "No receipt"
            : "Not dispatched"),
    }))
    .reverse();
}

export function distribution(rows: Decision[]) {
  const counts = new Map<string, number>();
  for (const r of rows) counts.set(r.outcome, (counts.get(r.outcome) ?? 0) + 1);
  return Array.from(counts, ([name, value]) => ({ name, value })).sort(
    (a, b) => b.value - a.value,
  );
}

export async function request<T>(token: string, body?: object): Promise<T> {
  const r = await fetch(body ? "/replay" : "/overview", {
    method: body ? "POST" : "GET",
    headers: {
      Authorization: "Bearer " + token,
      "Content-Type": "application/json",
    },
    body: body ? JSON.stringify(body) : undefined,
    cache: "no-store",
    redirect: "error",
    credentials: "omit",
    signal: AbortSignal.timeout(20000),
  });
  if (!r.ok)
    throw Error(
      r.status === 401 || r.status === 403
        ? "Check the admin token and session expiration."
        : r.status === 422
          ? "The policy failed validation. Check the tool names and fields."
          : r.status === 409
            ? "Audit verification failed. Replay is blocked."
            : "Request failed (HTTP " + r.status + ").",
    );
  return r.json();
}
