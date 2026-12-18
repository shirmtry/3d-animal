const { spawn, spawnSync } = require("node:child_process");
const path = require("node:path");

const ROOT = path.resolve(__dirname, "..");
const BASE = "http://localhost:3000";
const ALLOW_MISSING_GLB = process.env.ALLOW_MISSING_GLB === "1";

let server = null;

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function serverUp() {
  try {
    const response = await fetch(BASE + "/", { method: "HEAD" });
    return response.ok;
  } catch (error) {
    return false;
  }
}

async function ensureServer() {
  if (await serverUp()) return;
  const npx = process.platform === "win32" ? "npx.cmd" : "npx";
  server = spawn(npx, ["--yes", "serve", "public", "-l", "3000", "--no-clipboard"], {
    cwd: ROOT,
    stdio: "ignore",
    shell: false,
  });
  for (let attempt = 0; attempt < 60; attempt += 1) {
    await sleep(500);
    if (await serverUp()) return;
  }
  throw new Error("local server did not start on port 3000");
}

function finish() {
  if (server) {
    if (process.platform === "win32") {
      spawnSync("taskkill", ["/pid", String(server.pid), "/T", "/F"], { stdio: "ignore" });
    } else {
      server.kill("SIGTERM");
    }
    server = null;
  }
}

function report(label, passed, detail) {
  const state = passed ? "PASS" : "FAIL";
  console.log(`${state}  ${label}${detail ? "  (" + detail + ")" : ""}`);
  return passed;
}

async function checkHtml() {
  try {
    const response = await fetch(BASE + "/");
    const body = await response.text();
    const passed = response.status === 200 && body.toLowerCase().includes("model-viewer");
    return report("GET /", passed, "status " + response.status);
  } catch (error) {
    return report("GET /", false, error.message);
  }
}

async function checkManifest() {
  try {
    const response = await fetch(BASE + "/assets.json");
    const data = await response.json();
    const passed =
      response.status === 200 &&
      typeof data.model === "string" &&
      typeof data.space_url === "string";
    return report("GET /assets.json", passed, "status " + response.status);
  } catch (error) {
    return report("GET /assets.json", false, error.message);
  }
}

async function checkModel() {
  try {
    const response = await fetch(BASE + "/assets/animal.glb");
    if (response.status === 404 && ALLOW_MISSING_GLB) {
      return report("GET /assets/animal.glb", true, "placeholder allowed, status 404");
    }
    const buffer = await response.arrayBuffer();
    const passed = response.status === 200 && buffer.byteLength > 0;
    const detail =
      response.status === 200
        ? (buffer.byteLength / (1024 * 1024)).toFixed(2) + " MB"
        : "status " + response.status;
    return report("GET /assets/animal.glb", passed, detail);
  } catch (error) {
    return report("GET /assets/animal.glb", false, error.message);
  }
}

async function main() {
  await ensureServer();
  const results = [];
  results.push(await checkHtml());
  results.push(await checkManifest());
  results.push(await checkModel());
  const passed = results.every(Boolean);
  console.log(passed ? "VERIFY PASS" : "VERIFY FAIL");
  finish();
  process.exitCode = passed ? 0 : 1;
}

main().catch((error) => {
  console.error("FAIL  " + error.message);
  finish();
  process.exitCode = 1;
});
