#!/usr/bin/env node
/**
 * App Store Universal creative asset (5244×2950 PNG, no alpha).
 * JA + EN. Critical copy stays inside Apple's safe area (1402×962 @ 1921,660).
 *
 * Usage (from app-store-screenshots-editor/):
 *   node scripts/export-universal-creative.mjs
 *
 * Output: ../screenshots/export/asc/creative/universal-{ja,en}.png
 */
import { execFile } from "node:child_process";
import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";

const execFileAsync = promisify(execFile);

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const EDITOR_ROOT = path.resolve(__dirname, "..");
process.env.PLAYWRIGHT_BROWSERS_PATH ??= path.join(EDITOR_ROOT, ".playwright-browsers");

const OUT_DIR = path.resolve(EDITOR_ROOT, "../screenshots/export/asc/creative");

const W = 5244;
const H = 2950;
// Apple universal safe area
const SAFE = { x: 1921, y: 660, w: 1402, h: 962 };

const COPY = {
  ja: {
    brand: "トークシャッフル",
    headline: ["会話のきっかけが", "決まる"],
    sub: "1on1・アイスブレイクのお題",
  },
  en: {
    brand: "TALK SHUFFLE",
    headline: ["A conversation", "starter is set."],
    sub: "1:1s & icebreaker prompts",
  },
};

function htmlFor(locale, iconDataUrl) {
  const c = COPY[locale];
  const headlineHtml = c.headline.map((line) => `<div class="line">${escapeHtml(line)}</div>`).join("");
  return `<!DOCTYPE html>
<html lang="${locale}">
<head>
<meta charset="utf-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { width: ${W}px; height: ${H}px; overflow: hidden; background: #0D0D14; }
  .canvas {
    position: relative;
    width: ${W}px;
    height: ${H}px;
    background:
      radial-gradient(ellipse 900px 700px at 18% 22%, rgba(245,200,66,0.22), transparent 60%),
      radial-gradient(ellipse 1100px 800px at 82% 78%, rgba(245,200,66,0.16), transparent 55%),
      radial-gradient(ellipse 700px 500px at 70% 18%, rgba(120,90,40,0.18), transparent 60%),
      linear-gradient(165deg, #1a1520 0%, #0D0D14 45%, #0a0a10 100%);
    font-family: "Hiragino Sans", "Hiragino Kaku Gothic ProN", "Helvetica Neue", system-ui, sans-serif;
    color: #F0EEF8;
  }
  .glow {
    position: absolute;
    border-radius: 50%;
    filter: blur(40px);
    opacity: 0.35;
    pointer-events: none;
  }
  .g1 { width: 520px; height: 520px; left: 8%; top: 12%; background: #F5C842; }
  .g2 { width: 640px; height: 640px; right: 6%; bottom: 10%; background: #C9A227; }
  .g3 { width: 360px; height: 360px; left: 62%; top: 8%; background: #F5C842; opacity: 0.2; }
  .safe {
    position: absolute;
    left: ${SAFE.x}px;
    top: ${SAFE.y}px;
    width: ${SAFE.w}px;
    height: ${SAFE.h}px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    gap: 22px;
  }
  .icon {
    width: 168px;
    height: 168px;
    border-radius: 38px;
    box-shadow: 0 20px 50px rgba(0,0,0,0.45), 0 0 0 3px rgba(245,200,66,0.35);
  }
  .brand {
    font-size: 52px;
    font-weight: 700;
    letter-spacing: 0.12em;
    color: #F5C842;
    margin-top: 2px;
  }
  .headline {
    font-size: 148px;
    font-weight: 800;
    line-height: 1.1;
    letter-spacing: 0.01em;
    color: #F7F5FF;
    text-wrap: balance;
  }
  .headline .line { white-space: nowrap; }
  .sub {
    font-size: 44px;
    font-weight: 500;
    color: #A8A8C0;
    letter-spacing: 0.04em;
    margin-top: 0;
  }
</style>
</head>
<body>
  <div class="canvas">
    <div class="glow g1"></div>
    <div class="glow g2"></div>
    <div class="glow g3"></div>
    <div class="safe">
      <img class="icon" src="${iconDataUrl}" alt="" />
      <div class="brand">${escapeHtml(c.brand)}</div>
      <div class="headline">${headlineHtml}</div>
      <div class="sub">${escapeHtml(c.sub)}</div>
    </div>
  </div>
</body>
</html>`;
}

function escapeHtml(s) {
  return s.replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[ch]);
}

async function loadIconDataUrl() {
  const candidates = [
    path.resolve(EDITOR_ROOT, "../../assets/icon.png"),
    path.resolve(EDITOR_ROOT, "public/app-icon.png"),
    path.resolve(EDITOR_ROOT, "../../../assets/icon.png"),
  ];
  for (const p of candidates) {
    try {
      const buf = await fs.readFile(p);
      return `data:image/png;base64,${buf.toString("base64")}`;
    } catch {
      /* try next */
    }
  }
  throw new Error("App icon not found");
}

async function renderLocale(browser, locale, iconDataUrl) {
  const page = await browser.newPage({
    viewport: { width: W, height: H },
    deviceScaleFactor: 1,
  });
  try {
    await page.setContent(htmlFor(locale, iconDataUrl), { waitUntil: "networkidle" });
    await page.waitForTimeout(200);
    const outPath = path.join(OUT_DIR, `universal-${locale}.png`);
    await page.locator(".canvas").screenshot({ path: outPath, type: "png", omitBackground: false });
    return outPath;
  } finally {
    await page.close();
  }
}

async function flattenNoAlpha(pngPath) {
  // Pillow writes RGB with no alpha (ASC requirement). A fresh RGB image drops any source profile.
  const py = `
from PIL import Image
p = ${JSON.stringify(pngPath)}
im = Image.open(p).convert("RGBA")
bg = Image.new("RGB", im.size, (13, 13, 20))
bg.paste(im, mask=im.split()[-1])
bg.save(p, format="PNG", optimize=True)
print(bg.size, bg.mode)
`;
  await execFileAsync("python3", ["-c", py], { stdio: "inherit" });
}

async function main() {
  const icon = await loadIconDataUrl();
  const { chromium } = await import("playwright");
  const browser = await chromium.launch({ headless: true });
  try {
    await fs.mkdir(OUT_DIR, { recursive: true });
    for (const locale of ["ja", "en"]) {
      console.log(`Rendering ${locale}…`);
      const out = await renderLocale(browser, locale, icon);
      await flattenNoAlpha(out);
      const st = await fs.stat(out);
      console.log(`  → ${out} (${(st.size / 1024 / 1024).toFixed(2)} MB)`);
    }
  } finally {
    await browser.close();
  }
  console.log("\nDone. Upload universal-ja.png / universal-en.png to ASC Header (use also for Search Results).");
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
