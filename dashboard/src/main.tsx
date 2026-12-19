import { useState } from "react";
import { createRoot } from "react-dom/client";
import {
  ShieldCheck,
  PanelsTopLeft,
  UsersRound,
  KeyRound,
  BookOpenCheck,
  ListChecks,
  Stamp,
  GitFork,
  ScrollText,
  GitCompareArrows,
  ChartColumn,
  Activity,
  LogOut,
  RefreshCw,
  ArrowRight,
  Server,
  Menu,
  X,
  type LucideIcon,
} from "lucide-react";
import { View } from "./views";
import { request, type Data } from "./model";
import "./style.css";

const links: [string, LucideIcon, string?][] = [
  ["Overview", PanelsTopLeft, "Workspace"],
  ["Agents", UsersRound],
  ["Capabilities", KeyRound],
  ["Policies", BookOpenCheck],
  ["Decisions", ListChecks, "Activity"],
  ["Approvals", Stamp],
  ["Provenance", GitFork],
  ["Audit", ScrollText],
  ["Policy replay", GitCompareArrows, "Analysis"],
  ["Benchmarks", ChartColumn],
  ["System health", Activity],
];
function Brand() {
  return (
    <div className="brand">
      <span>
        <ShieldCheck />
      </span>
      CapabilityGate
    </div>
  );
}

function Console() {
  const [page, setPage] = useState("Overview");
  const [session, setSession] = useState<{
    d: Data;
    token: string;
    stamp: number;
  }>();
  const [busy, setBusy] = useState(false),
    [error, setError] = useState(""),
    [menu, setMenu] = useState(false);
  function go(p: string) {
    setPage(p);
    setMenu(false);
    window.scrollTo(0, 0);
  }
  function logout() {
    setSession(undefined);
    setError("");
    go("Overview");
  }
  async function connect(token: string) {
    setBusy(true);
    setError("");
    try {
      const d = await request<Data>(token);
      setSession({ d, token, stamp: Date.now() });
    } catch (e) {
      logout();
      setError(
        e instanceof Error && !(e instanceof TypeError)
          ? e.message
          : "Cannot reach the local gateway. Check that cg serve is running.",
      );
    } finally {
      setBusy(false);
    }
  }
  if (!session)
    return (
      <main className="login">
        <form
          className="panel"
          autoComplete="off"
          onSubmit={(e) => {
            e.preventDefault();
            const f = e.currentTarget;
            const value = String(new FormData(f).get("session") ?? "").trim();
            f.reset();
            void connect(value);
          }}
        >
          <Brand />
          <h1>Open local console</h1>
          <p>
            Inspect tool decisions, verify the audit journal and test policy
            changes on recorded actions.
          </p>
          <label>
            Admin token
            <input
              type="password"
              name="session"
              placeholder="Paste your session token"
              required
              autoComplete="off"
              disabled={busy}
            />
          </label>
          {error && <p role="alert">{error}</p>}
          <button type="submit" className="primary" disabled={busy}>
            {busy ? "Connecting…" : "Connect"}
            <ArrowRight />
          </button>
          <p className="note">
            The console keeps the token in memory until you disconnect or
            reload.
          </p>
          <details>
            <summary>Where do I find the token?</summary>
            <p>
              Use the token printed by <code>cg init</code> or{" "}
              <code>cg demo --persist</code> for the database served by this
              gateway.
            </p>
          </details>
        </form>
      </main>
    );
  const { d, token, stamp } = session;
  return (
    <div className="shell">
      <aside className={menu ? "visible" : ""}>
        <Brand />
        <nav aria-label="Console">
          {links.map(([name, Icon, group]) => (
            <div key={name}>
              {group && <small>{group}</small>}
              <button
                onClick={() => go(name)}
                aria-current={name === page ? "page" : undefined}
              >
                <Icon />
                {name}
              </button>
            </div>
          ))}
        </nav>
        <button disabled={busy} onClick={logout}>
          <LogOut />
          Disconnect
        </button>
      </aside>
      <div className="workspace">
        <header>
          <div className="row">
            <button
              className="menu"
              aria-label="Toggle navigation"
              aria-expanded={menu}
              onClick={() => setMenu(!menu)}
            >
              {menu ? <X /> : <Menu />}
            </button>
            <Server />
            Local gateway <span className="slash">/</span>
            <code>{d.principal[0]?.tenant}</code>
          </div>
          <span className="badge">Synthetic tools</span>
        </header>
        <main className="content">
          <div className="bar flat">
            <div>
              <h1>{page}</h1>
              <p className="stamp">
                Snapshot · {new Date(stamp).toLocaleString()}
              </p>
            </div>
            <button disabled={busy} onClick={() => connect(token)}>
              <RefreshCw />
              {busy ? "Updating…" : "Refresh"}
            </button>
          </div>
          {!d.audit.valid && (
            <p role="alert">
              Journal verification failed. Treat displayed records as untrusted.
            </p>
          )}
          <View
            key={page + stamp}
            d={d}
            page={page}
            go={go}
            token={token}
            now={stamp / 1000}
          />
        </main>
      </div>
    </div>
  );
}
createRoot(document.getElementById("root")!).render(<Console />);
