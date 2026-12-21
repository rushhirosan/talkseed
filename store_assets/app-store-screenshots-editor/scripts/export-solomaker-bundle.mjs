#!/usr/bin/env node
/**
 * Start the editor (if needed), run Export bundle, extract ja 6.5" JPEGs for Solomaker.
 *
 * Usage (from app-store-screenshots-editor/):
 *   node scripts/export-solomaker-bundle.mjs
 *
 * Output: ../solomaker/01-hero.jpg … 05-group-discussion.jpg (5 slides, ja, 1284×2778)
 */
import fs from "node:fs/promises";
import path from "node:path";
import { EDITOR_ROOT, ZIP_DIR, withDevServer } from "./lib/dev-server.mjs";
import { exportBundleZip, extractZip } from "./lib/export-bundle.mjs";

const OUT_DIR = path.resolve(EDITOR_ROOT, "../solomaker");

const SOLOMAKER_FILES = [
  { src: "01-hero.jpg", dest: "01-hero.jpg" },
  { src: "02-device-bottom.jpg", dest: "02-3d-dice.jpg" },
  { src: "03-device-bottom.jpg", dest: "03-session.jpg" },
  { src: "04-device-top.jpg", dest: "04-value-cards.jpg" },
  { src: "05-device-bottom.jpg", dest: "05-group-talk.jpg" },
];

async function extractSolomaker(zipPath) {
  await fs.mkdir(OUT_DIR, { recursive: true });
  const extractDir = path.join(ZIP_DIR, "unzipped");
  await extractZip(zipPath, extractDir);

  const jaDir = path.join(extractDir, "ios", "iphone", "1284x2778", "ja");
  try {
    await fs.access(jaDir);
  } catch {
    throw new Error(`Expected ${jaDir} in ZIP — check export device is iPhone`);
  }

  for (const { src, dest } of SOLOMAKER_FILES) {
    const from = path.join(jaDir, src);
    const to = path.join(OUT_DIR, dest);
    await fs.copyFile(from, to);
    const stat = await fs.stat(to);
    const mb = (stat.size / (1024 * 1024)).toFixed(2);
    console.log(`  ${dest} (${mb} MB)`);
  }
}

async function main() {
  await withDevServer(async () => {
    const zipPath = await exportBundleZip({
      exportingMessage: "Exporting (all iPhone sizes × locales × slides — may take a few minutes)…",
    });
    console.log('\nExtracting Solomaker set (ja, 6.5")…');
    await extractSolomaker(zipPath);
    console.log(`\nDone → ${OUT_DIR}`);
  });
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
