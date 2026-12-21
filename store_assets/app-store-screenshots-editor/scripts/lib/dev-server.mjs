import { spawn } from "node:child_process";
import http from "node:http";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
export const EDITOR_ROOT = path.resolve(__dirname, "../..");
export const ZIP_DIR = path.resolve(EDITOR_ROOT, ".export-tmp");

export const PORT = Number(process.env.PORT || 3000);
export const BASE = `http://127.0.0.1:${PORT}`;

export function waitForServer(ms = 120_000) {
  const start = Date.now();
  return new Promise((resolve, reject) => {
    const tick = () => {
      const req = http.get(`${BASE}/api/project`, (res) => {
        res.resume();
        if (res.statusCode === 200) resolve();
        else if (Date.now() - start > ms) reject(new Error("Server timeout"));
        else setTimeout(tick, 500);
      });
      req.on("error", () => {
        if (Date.now() - start > ms) reject(new Error("Server timeout"));
        else setTimeout(tick, 500);
      });
    };
    tick();
  });
}

function startDevServer() {
  return spawn("npm", ["run", "dev", "--", "-p", String(PORT)], {
    cwd: EDITOR_ROOT,
    stdio: "ignore",
    env: { ...process.env, PORT: String(PORT) },
  });
}

/** Use an already-running editor, or start one and stop it when `fn` finishes. */
export async function withDevServer(fn) {
  let devChild = null;
  try {
    try {
      await waitForServer(3_000);
      console.log(`Using existing dev server at ${BASE}`);
    } catch {
      console.log(`Starting dev server on port ${PORT}…`);
      devChild = startDevServer();
      await waitForServer(120_000);
    }
    return await fn();
  } finally {
    if (devChild) devChild.kill("SIGTERM");
  }
}
