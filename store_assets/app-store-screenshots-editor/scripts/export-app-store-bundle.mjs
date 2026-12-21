#!/usr/bin/env node
/**
 * Export App Store screenshot JPEGs (ja + en) via the editor's Export bundle.
 *
 * Usage (from app-store-screenshots-editor/):
 *   node scripts/export-app-store-bundle.mjs
 *   DEVICE=iphone node scripts/export-app-store-bundle.mjs
 *   DEVICE=ipad node scripts/export-app-store-bundle.mjs
 *
 * Output:
 *   ../screenshots/export/asc/{iphone|ipad}/{size}/{ja|en}/01-….jpg
 */
import { execFile } from "node:child_process";
import fs from "node:fs/promises";
import path from "node:path";
import { promisify } from "node:util";
import { EDITOR_ROOT, ZIP_DIR, withDevServer } from "./lib/dev-server.mjs";
import { exportBundleZip, extractZip } from "./lib/export-bundle.mjs";

const execFileAsync = promisify(execFile);

const DEVICE = (process.env.DEVICE || "iphone").toLowerCase(); // iphone | ipad
const OUT_ROOT = path.resolve(EDITOR_ROOT, "../screenshots/export/asc", DEVICE);

const LOCALES = ["ja", "en"];

/** Prefer sizes ASC currently asks for most often. */
const SIZE_DIRS =
  DEVICE === "ipad"
    ? ["2064x2752", "2048x2732"]
    : ["1320x2868", "1284x2778", "1206x2622", "1125x2436"];

async function ensureDeviceSelected(page) {
  // Wait for editor hydrate (file project load).
  await page.getByRole("button", { name: /Export bundle/i }).waitFor({
    state: "visible",
    timeout: 60_000,
  });
  await page.waitForTimeout(1500);

  // Force iOS platform tab, then device.
  await page.getByRole("tab", { name: /^iOS$/i }).click();
  await page.waitForTimeout(400);

  const trigger = page.locator('[role="combobox"]').first();
  await trigger.waitFor({ state: "visible", timeout: 30_000 });
  const wantLabel = DEVICE === "ipad" ? /iPad/i : /iPhone/i;
  const current = ((await trigger.textContent()) || "").toLowerCase();
  const want = DEVICE === "ipad" ? "ipad" : "iphone";
  if (!current.includes(want)) {
    await trigger.click();
    await page.getByRole("option", { name: wantLabel }).first().click();
    await page.waitForTimeout(800);
  }

  // Always re-select so React state matches, even when the label already shows it.
  await page.getByRole("tab", { name: /^iOS$/i }).click();
  await trigger.click();
  await page.getByRole("option", { name: wantLabel }).first().click();
  await page.waitForTimeout(1000);
}

async function listFiles(dir) {
  try {
    return await fs.readdir(dir);
  } catch {
    return [];
  }
}

async function extractAsc(zipPath) {
  await fs.rm(OUT_ROOT, { recursive: true, force: true });
  await fs.mkdir(OUT_ROOT, { recursive: true });

  const extractDir = path.join(ZIP_DIR, `unzipped-${DEVICE}`);
  await extractZip(zipPath, extractDir);

  // ZIP layout from editor: ios/{iphone|ipad}/{WxH}/{locale}/*.jpg
  const deviceKey = DEVICE === "ipad" ? "ipad" : "iphone";
  let copied = 0;

  for (const size of SIZE_DIRS) {
    for (const locale of LOCALES) {
      const fromDir = path.join(extractDir, "ios", deviceKey, size, locale);
      const files = (await listFiles(fromDir))
        .filter((f) => /\.(jpe?g|png)$/i.test(f))
        .sort();
      if (!files.length) {
        console.warn(`  skip (missing): ios/${deviceKey}/${size}/${locale}`);
        continue;
      }
      const toDir = path.join(OUT_ROOT, size, locale);
      await fs.mkdir(toDir, { recursive: true });
      let i = 1;
      for (const file of files) {
        const ext = path.extname(file).toLowerCase() === ".png" ? ".jpg" : path.extname(file);
        const destName = `${String(i).padStart(2, "0")}${ext === ".jpeg" ? ".jpg" : ext}`;
        const from = path.join(fromDir, file);
        const to = path.join(toDir, destName);
        if (path.extname(file).toLowerCase() === ".png") {
          // Convert PNG→JPEG with sips when needed (ASC prefers no-alpha).
          try {
            await execFileAsync("sips", ["-s", "format", "jpeg", "-s", "formatOptions", "95", from, "--out", to]);
          } catch {
            await fs.copyFile(from, to.replace(/\.jpg$/, ".png"));
          }
        } else {
          await fs.copyFile(from, to);
        }
        const stat = await fs.stat(to);
        console.log(`  ${size}/${locale}/${destName} (${(stat.size / 1024).toFixed(0)} KB)`);
        copied += 1;
        i += 1;
      }
    }
  }

  if (!copied) {
    throw new Error(`No files extracted for ${DEVICE}. Check ZIP layout under ${extractDir}`);
  }
  console.log(`\nCopied ${copied} files → ${OUT_ROOT}`);
}

async function main() {
  if (!["iphone", "ipad"].includes(DEVICE)) {
    throw new Error(`DEVICE must be iphone or ipad (got ${DEVICE})`);
  }

  await withDevServer(async () => {
    const zipPath = await exportBundleZip({
      clearStorage: true,
      preparePage: ensureDeviceSelected,
      fallbackZipName: `export-${DEVICE}.zip`,
      exportingMessage: `Exporting ${DEVICE} (all sizes × locales × slides — may take a few minutes)…`,
    });
    console.log("\nExtracting ASC set…");
    await extractAsc(zipPath);
    console.log("\nDone.");
  });
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
