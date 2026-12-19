import { chromium } from "playwright-core";
import { execFileSync, spawn } from "node:child_process";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { once } from "node:events";
import { createServer } from "node:net";
import { setTimeout as delay } from "node:timers/promises";
import assert from "node:assert/strict";

const cwd = fileURLToPath(new URL("../../", import.meta.url));
const scratch = mkdtempSync(join(tmpdir(), "cg-console-"));
const options = {
  cwd,
  windowsHide: true,
  env: { ...process.env, CG_DB: join(scratch, "demo.db"), CG_TOKEN: "" },
};
const cg = join(
  cwd,
  ".venv",
  process.platform === "win32" ? "Scripts/cg.exe" : "bin/cg",
);
const socket = createServer();
socket.listen(0, "127.0.0.1");
await once(socket, "listening");
const { port } = socket.address();
socket.close();
await once(socket, "close");
let server, browser;
try {
  const { token } = JSON.parse(
    execFileSync(cg, ["demo", "--persist"], options),
  );
  assert.ok(token);
  // Execute the CLI with the interpreter directly so shutdown also works on Windows.
  const python = join(
    cwd,
    ".venv",
    process.platform === "win32" ? "Scripts/python.exe" : "bin/python",
  );
  server = spawn(
    python,
    [
      "-c",
      "from capabilitygate.cli import app; app()",
      "serve",
      "--port",
      String(port),
    ],
    options,
  );
  const url = "http://127.0.0.1:" + port + "/";
  for (let i = 0; i < 100; i++) {
    if (server.exitCode !== null) throw Error("Server exited");
    if (
      await fetch(url)
        .then((r) => r.ok)
        .catch(() => false)
    )
      break;
    await delay(150);
  }
  browser = await chromium.launch({
    channel: process.env.CG_BROWSER || "chrome",
    headless: true,
  });
  const page = await browser.newPage({
    viewport: { width: 1366, height: 900 },
  });
  const errors = [];
  page.setDefaultTimeout(6000);
  page.on("pageerror", (e) => errors.push(e.message));
  const button = (name) => page.getByRole("button", { name, exact: true });
  const nav = async (name) => {
    if (await button("Toggle navigation").isVisible())
      await button("Toggle navigation").click();
    await page
      .getByRole("navigation")
      .getByRole("button", { name, exact: true })
      .click();
    await page.getByRole("heading", { name, exact: true, level: 1 }).waitFor();
  };
  await page.goto(url);
  await page.getByLabel("Admin token").fill("invalid");
  await button("Connect").click();
  await page.getByRole("alert").waitFor();
  await page.getByLabel("Admin token").fill(token);
  await button("Connect").click();
  await page.getByText("Chain verified", { exact: true }).waitFor();
  await page.locator(".recharts-sector").first().waitFor();
  assert.equal(await page.locator("tbody tr").count(), 5);
  if (process.env.CG_SNAPSHOT)
    await page.screenshot({
      path: join(process.env.CG_SNAPSHOT, "overview.png"),
    });
  for (const name of [
    "Agents",
    "Capabilities",
    "Policies",
    "Decisions",
    "Approvals",
    "Audit",
    "Benchmarks",
    "System health",
    "Provenance",
  ])
    await nav(name);
  await page.locator(".node[aria-pressed=false]").first().click();
  await nav("Decisions");
  await page.getByRole("searchbox").fill("FLOW");
  assert.equal(await page.locator("tbody tr").count(), 1);
  await page.locator(".toggle").first().click();
  await page.locator("pre").waitFor();
  await nav("Policy replay");
  await page.getByLabel("Candidate policy").fill('{"bad":1}');
  await button("Compare policy").click();
  await page.getByRole("alert").waitFor();
  await page.getByLabel("Candidate policy").fill("{}");
  await button("Compare policy").click();
  await page.getByText("3 of 5 decisions changed").waitFor();
  await nav("Overview");
  const refreshed = page.waitForResponse(
    (r) => r.url().endsWith("/overview") && r.ok(),
  );
  await button("Refresh").click();
  await refreshed;
  await page.setViewportSize({ width: 390, height: 844 });
  await nav("Agents");
  await nav("Overview");
  await page.locator(".recharts-sector").first().waitFor();
  if (process.env.CG_SNAPSHOT)
    await page.screenshot({
      path: join(process.env.CG_SNAPSHOT, "mobile.png"),
    });
  assert.ok(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  );
  await button("Toggle navigation").click();
  await button("Disconnect").click();
  await page.getByLabel("Admin token").waitFor();
  assert.deepEqual(errors, []);
  console.log("Passed console checks in " + browser.version());
} finally {
  await browser?.close();
  if (server && server.exitCode === null) {
    server.kill();
    await once(server, "exit");
  }
  rmSync(scratch, { recursive: true, force: true, maxRetries: 5 });
}
