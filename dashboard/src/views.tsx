import { useState, Fragment, lazy, Suspense } from "react";
import {
  ChevronRight,
  ChevronDown,
  Search,
  ArrowRight,
  ShieldCheck,
  ShieldAlert,
  GitCompareArrows,
  CheckCircle2,
  OctagonX,
  Timer,
  Layers,
} from "lucide-react";
import {
  type Data,
  type Entity,
  type Node,
  type Report,
  request,
  decisions,
  grantState,
  labels,
  distribution,
} from "./model";
const Ring = lazy(() => import("./ring"));
const short = (s: string) => s.slice(0, 8);
const colors: Record<string, string> = {
  ALLOW: "#10765c",
  DENY: "#be4e3e",
  REQUIRE_APPROVAL: "#bb790e",
  ERROR: "#793880",
};
const friendly = (s: string) => s.replaceAll("_", " ").toLowerCase();
function cell(k: string, v: unknown) {
  if (v === undefined || v === null || v === "") return "—";
  if (["time", "created", "expires", "issued"].includes(k))
    return new Date(Number(v) * 1000).toLocaleString();
  const s = Array.isArray(v) ? v.join(", ") : String(v);
  if (
    [
      "id",
      "actor",
      "subject",
      "policy",
      "parent",
      "author",
      "event",
      "decision",
      "digest",
    ].includes(k)
  )
    return <code title={s}>{short(s)}</code>;
  if (
    ["state", "outcome", "execution", "before", "after", "status"].includes(k)
  )
    return (
      <span className="tag" data-status={s}>
        {friendly(s)}
      </span>
    );
  return s || "—";
}

export function Table({
  rows,
  cols,
  title,
  limit = 15,
  extra,
}: {
  rows: Entity[];
  cols: string;
  title: string;
  limit?: number;
  extra?: (r: Entity) => React.ReactNode;
}) {
  const keys = cols.split(" ");
  const [filter, setFilter] = useState(""),
    [page, setPage] = useState(0),
    [open, setOpen] = useState("");
  const matches = filter
    ? rows.filter((r) =>
        JSON.stringify(r).toLowerCase().includes(filter.toLowerCase()),
      )
    : rows;
  const first = page * limit;
  return (
    <section className="panel">
      <div className="bar">
        <h2>
          {title} <small>{matches.length}</small>
        </h2>
        <label className="filter">
          <Search size={15} />
          <input
            type="search"
            value={filter}
            placeholder="Filter records"
            aria-label={"Filter " + title}
            onChange={(e) => {
              setFilter(e.target.value);
              setPage(0);
            }}
          />
        </label>
      </div>
      {matches.length ? (
        <div className="scroll">
          <table>
            <thead>
              <tr>
                <th aria-label="Details" />
                {keys.map((k) => (
                  <th key={k}>{friendly(k)}</th>
                ))}
                {extra && <th>Explore</th>}
              </tr>
            </thead>
            <tbody>
              {matches.slice(first, first + limit).map((r) => (
                <Fragment key={r.id}>
                  <tr>
                    <td>
                      <button
                        className="toggle"
                        aria-expanded={open === r.id}
                        aria-label={"Inspect " + r.id}
                        onClick={() => setOpen(open === r.id ? "" : r.id)}
                      >
                        {open === r.id ? <ChevronDown /> : <ChevronRight />}
                      </button>
                    </td>
                    {keys.map((k) => (
                      <td key={k}>{cell(k, r[k])}</td>
                    ))}
                    {extra && <td>{extra(r)}</td>}
                  </tr>
                  {open === r.id && (
                    <tr>
                      <td colSpan={keys.length + 2}>
                        <pre>{JSON.stringify(r, null, 2)}</pre>
                      </td>
                    </tr>
                  )}
                </Fragment>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <p className="pad">
          {filter
            ? "No records match this filter."
            : "No records in this snapshot."}
        </p>
      )}
      {matches.length > limit && (
        <div className="bar">
          <span>
            {first + 1}–{Math.min(matches.length, first + limit)} of{" "}
            {matches.length}
          </span>
          <div className="row">
            <button disabled={!page} onClick={() => setPage(page - 1)}>
              Previous
            </button>
            <button
              disabled={first + limit >= matches.length}
              onClick={() => setPage(page + 1)}
            >
              Next
            </button>
          </div>
        </div>
      )}
    </section>
  );
}

const cols = "time tool resource outcome reason execution";
function Overview({
  d,
  go,
  now,
}: {
  d: Data;
  go: (s: string) => void;
  now: number;
}) {
  const rows = decisions(d);
  const pie = distribution(rows).map((x) => ({ ...x, fill: colors[x.name] }));
  const cards = [
    { name: "Decisions", value: rows.length, Icon: Layers, page: "Decisions" },
    {
      name: "Executed",
      value: d.outcome.filter((x) => x.execution === "SUCCEEDED").length,
      Icon: CheckCircle2,
      page: "System health",
    },
    {
      name: "Denied",
      value: rows.filter((x) => x.outcome === "DENY").length,
      Icon: OctagonX,
      page: "Decisions",
    },
    {
      name: "Awaiting review",
      value: d.approval.filter((x) => x.state === "PENDING" && x.expires > now)
        .length,
      Icon: Timer,
      page: "Approvals",
    },
  ];
  return (
    <>
      <div className="stats">
        {cards.map(({ name, value, Icon, page }) => (
          <button className="stat" key={name} onClick={() => go(page)}>
            <span className="row">
              <Icon />
              {name}
            </span>
            <strong>{value}</strong>
          </button>
        ))}
      </div>
      <div className="split">
        <section className="panel pad">
          <h2>Decision mix</h2>
          {pie.length ? (
            <div className="mix">
              <Suspense fallback={<p>Loading chart…</p>}>
                <Ring data={pie} />
              </Suspense>
              <div className="legend">
                {pie.map((x) => (
                  <div key={x.name}>
                    <i style={{ background: x.fill }} />
                    {friendly(x.name)} <b>{x.value}</b>
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <p>No recorded decisions.</p>
          )}
        </section>
        <section className="panel pad">
          <div className="bar flat">
            <h2>Audit integrity</h2>
            {d.audit.valid ? (
              <ShieldCheck color="#10765c" />
            ) : (
              <ShieldAlert color="#be4e3e" />
            )}
          </div>
          <h3>{d.audit.valid ? "Chain verified" : "Verification failed"}</h3>
          <p>
            {d.audit.events.length} events in the verified prefix. Check against
            a stored checkpoint to detect truncation.
          </p>
          <button className="link" onClick={() => go("Audit")}>
            Inspect journal <ArrowRight />
          </button>
        </section>
      </div>
      <Table title="Recent decisions" rows={rows} cols={cols} limit={7} />
    </>
  );
}

function Lineage({ d }: { d: Data }) {
  const nodes = d.lineage;
  const [id, set] = useState(nodes.at(-1)?.id);
  const node = nodes.find((r) => r.id === id);
  const card = (r: Node) => (
    <button
      className="node"
      key={r.id}
      aria-pressed={id === r.id}
      onClick={() => set(r.id)}
    >
      <b>{r.tool}</b>
      <code>
        {short(r.id)} · {r.resource}
      </code>
      <span>{labels[r.label]}</span>
    </button>
  );
  return (
    <>
      {node && (
        <section className="panel pad">
          <h2>Data lineage</h2>
          <p>
            Choose a neighbor to follow the context that contributed to this
            action.
          </p>
          <div className="graph">
            <div>
              <small>Parents</small>
              {nodes.filter((n) => node.parents.includes(n.id)).map(card)}
              {!node.parents.length && "No parents"}
            </div>
            <ArrowRight />
            <div>
              <small>Selected</small>
              {card(node)}
            </div>
            <ArrowRight />
            <div>
              <small>Children</small>
              {nodes.filter((n) => n.parents.includes(node.id)).map(card)}
              {!nodes.some((n) => n.parents.includes(node.id)) && "No children"}
            </div>
          </div>
        </section>
      )}
      <Table
        title="Lineage records"
        rows={nodes
          .map((n) => ({ ...n, classification: labels[n.label] }))
          .reverse()}
        cols="id tool resource classification integrity task"
        extra={(r) => (
          <button
            onClick={() => {
              set(r.id);
              window.scrollTo(0, 0);
            }}
          >
            Focus
          </button>
        )}
      />
    </>
  );
}

function Replay({ d, token }: { d: Data; token: string }) {
  const [text, setText] = useState(
    JSON.stringify(d.policy.find((p) => p.active)?.rules ?? {}, null, 2),
  );
  const [result, setResult] = useState<Report>();
  const [error, setError] = useState(""),
    [busy, setBusy] = useState(false);
  async function compare() {
    setBusy(true);
    setError("");
    setResult(undefined);
    try {
      const candidate = JSON.parse(text);
      if (
        candidate === null ||
        Array.isArray(candidate) ||
        typeof candidate !== "object"
      )
        throw SyntaxError();
      setResult(await request<Report>(token, candidate));
    } catch (e) {
      setError(
        e instanceof SyntaxError
          ? "Enter a JSON object."
          : e instanceof Error
            ? e.message
            : "Replay failed.",
      );
    } finally {
      setBusy(false);
    }
  }
  return (
    <>
      <section className="panel pad">
        <h2>Candidate policy</h2>
        <p>
          Compare decisions with historical context held fixed. No tools run and
          the policy stays unchanged.
        </p>
        <textarea
          aria-label="Candidate policy"
          value={text}
          spellCheck={false}
          disabled={busy}
          onChange={(e) => {
            setText(e.target.value);
            setResult(undefined);
          }}
        />
        <button
          disabled={busy || !d.audit.valid}
          className="primary"
          onClick={compare}
        >
          <GitCompareArrows />
          {busy ? "Comparing…" : "Compare policy"}
        </button>
        {error && <p role="alert">{error}</p>}
      </section>
      {result && (
        <>
          <section className="panel pad">
            <h2>
              {result.changed} of {result.total} decisions changed
            </h2>
            <p>
              {result.newly_permitted} newly allowed · {result.newly_blocked}{" "}
              newly blocked · {result.unreplayable} unreplayable ·{" "}
              {result.errors} errors
            </p>
            <details>
              <summary>Trace and transition counts</summary>
              <pre>
                {JSON.stringify({ ...result, rows: undefined }, null, 2)}
              </pre>
            </details>
          </section>
          <Table
            rows={result.rows}
            title="Transitions"
            cols="id before after old_reason reason"
          />
        </>
      )}
    </>
  );
}

function Bench({ data }: { data: Data["benchmark"] }) {
  if (!data)
    return (
      <section className="panel pad">
        <h2>No measurements loaded</h2>
        <p>Run the benchmark into results/performance and refresh.</p>
      </section>
    );
  const samples = ["authorization_ms", "full_ms", "pdp_ms", "burst_ms"]
    .filter((k) => data[k])
    .map((k) => ({ id: k, component: friendly(k), ...(data[k] as object) }));
  return (
    <>
      <section className="panel pad">
        <h2>Synthetic performance run</h2>
        <p>Local results file, independent of tenant history.</p>
        <dl className="measurements">
          {Object.entries({
            count: "Sequential requests",
            agents: "Concurrent agents",
            throughput: "Requests per second",
            replay_per_second: "Replays per second",
            cpu_percent: "CPU (%)",
            rss_bytes: "Resident memory (bytes)",
            growth_bytes: "Storage growth (bytes)",
            newly_blocked: "Newly blocked",
            failures: "Failures",
          }).map(([k, name]) =>
            typeof data[k] === "number" ? (
              <div key={k}>
                <dt>{name}</dt>
                <dd>
                  {data[k].toLocaleString(undefined, {
                    maximumFractionDigits: 3,
                  })}
                </dd>
              </div>
            ) : null,
          )}
        </dl>
        <details>
          <summary>Full measurement record</summary>
          <pre>{JSON.stringify(data, null, 2)}</pre>
        </details>
      </section>
      {samples.length > 0 && (
        <Table
          title="Latency percentiles"
          cols="component p50 p95 p99"
          rows={samples}
        />
      )}
    </>
  );
}

export function View({
  d,
  page,
  go,
  token,
  now,
}: {
  d: Data;
  page: string;
  go: (s: string) => void;
  token: string;
  now: number;
}) {
  switch (page) {
    case "Agents":
      return (
        <Table
          title="Principals"
          rows={d.principal.map((p) => ({
            ...p,
            status: p.suspended ? "Suspended" : "Active",
            tasks: [
              ...new Set(
                d.grant.filter((g) => g.subject === p.id).map((g) => g.task),
              ),
            ],
          }))}
          cols="name role status tasks id created"
        />
      );
    case "Capabilities":
      return (
        <Table
          title="Grants"
          rows={d.grant
            .map((g) => ({
              ...g,
              status: grantState(g, d, now),
              usage: g.calls + " / " + g.max_calls,
            }))
            .reverse()}
          cols="tool task status usage resources parent expires"
        />
      );
    case "Policies":
      return (
        <Table
          title="Version history"
          rows={d.policy
            .map((p) => ({
              ...p,
              status: p.active ? "Active" : "Historical",
              validation: p.valid ? "Passed" : "Failed",
            }))
            .reverse()}
          cols="id status validation author digest parent time"
        />
      );
    case "Decisions":
      return <Table title="Decision history" rows={decisions(d)} cols={cols} />;
    case "Approvals":
      return (
        <Table
          title="Review requests"
          rows={d.approval
            .map((a) => ({
              ...a,
              status:
                ["APPROVED", "PENDING"].includes(a.state) && a.expires <= now
                  ? "Expired"
                  : a.state,
            }))
            .reverse()}
          cols="id status actor tool resource task expires"
        />
      );
    case "Provenance":
      return <Lineage d={d} />;
    case "Audit":
      return (
        <>
          <section className="panel pad">
            <h2>{d.audit.valid ? "Chain verified" : "Invalid chain"}</h2>
            <p>
              Refreshing verifies the journal again and records the inspection.
            </p>
            {d.audit.checkpoint && (
              <pre>{JSON.stringify(d.audit.checkpoint, null, 2)}</pre>
            )}
          </section>
          <Table
            title="Journal events"
            rows={[...d.audit.events].reverse()}
            cols="seq kind actor decision time"
          />
        </>
      );
    case "Policy replay":
      return <Replay d={d} token={token} />;
    case "Benchmarks":
      return <Bench data={d.benchmark} />;
    case "System health":
      return (
        <>
          <section className="panel pad">
            <h2>Last successful snapshot</h2>
            <p>
              API responded ·{" "}
              {d.policy.some((p) => p.active)
                ? "Active policy"
                : "No active policy"}{" "}
              · {d.audit.valid ? "Audit passed" : "Audit failed"}
            </p>
          </section>
          <Table
            title="Execution failures"
            rows={decisions(d).filter(
              (r) =>
                r.outcome === "ERROR" ||
                ["FAILED", "OUTCOME_UNKNOWN", "No receipt"].includes(
                  r.execution,
                ),
            )}
            cols={cols}
          />
          <Table
            title="Registry overrides"
            rows={d.registry.map((r) => ({ ...r, id: String(r.tool) }))}
            cols="tool enabled"
          />
        </>
      );
    default:
      return <Overview d={d} go={go} now={now} />;
  }
}
