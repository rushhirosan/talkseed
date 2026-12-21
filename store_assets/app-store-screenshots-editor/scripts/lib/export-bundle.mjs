import { execFile } from "node:child_process";
import fs from "node:fs/promises";
import path from "node:path";
import { promisify } from "node:util";
import { BASE, EDITOR_ROOT, ZIP_DIR } from "./dev-server.mjs";

const execFileAsync = promisify(execFile);

process.env.PLAYWRIGHT_BROWSERS_PATH ??= path.join(EDITOR_ROOT, ".playwright-browsers");

/**
 * Open the editor, click Export bundle, and save the downloaded ZIP.
 *
 * @param {object} [options]
 * @param {(page: import("playwright").Page) => Promise<void>} [options.preparePage]
 * @param {boolean} [options.clearStorage] Clear localStorage and reload before export.
 * @param {string} [options.fallbackZipName] Used when the download has no suggested name.
 * @param {string} options.exportingMessage
 */
export async function exportBundleZip({
  preparePage,
  clearStorage = false,
  fallbackZipName,
  exportingMessage,
} = {}) {
  const { chromium } = await import("playwright");
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({ acceptDownloads: true });
  const page = await context.newPage();

  try {
    console.log("Opening editor…");
    if (clearStorage) {
      await page.goto(BASE, { waitUntil: "domcontentloaded", timeout: 120_000 });
      await page.evaluate(() => {
        try {
          localStorage.clear();
        } catch {
          /* ignore */
        }
      });
      await page.reload({ waitUntil: "networkidle", timeout: 120_000 });
    } else {
      await page.goto(BASE, { waitUntil: "networkidle", timeout: 120_000 });
    }

    if (preparePage) await preparePage(page);

    const exportBtn = page.getByRole("button", { name: /Export bundle/i });
    await exportBtn.waitFor({ state: "visible", timeout: 60_000 });

    console.log(exportingMessage);
    const downloadPromise = page.waitForEvent("download", { timeout: 600_000 });
    await exportBtn.click();

    await page
      .getByRole("button", { name: /^Exporting/i })
      .waitFor({ state: "visible", timeout: 30_000 })
      .catch(() => {});

    const download = await downloadPromise;
    await exportBtn.waitFor({ state: "visible", timeout: 600_000 });

    await fs.mkdir(ZIP_DIR, { recursive: true });
    const filename = download.suggestedFilename() || fallbackZipName;
    if (!filename) throw new Error("Export download has no filename");
    const zipPath = path.join(ZIP_DIR, filename);
    await download.saveAs(zipPath);
    console.log("Saved ZIP:", zipPath);
    return zipPath;
  } finally {
    await browser.close();
  }
}

export async function extractZip(zipPath, extractDir) {
  await fs.rm(extractDir, { recursive: true, force: true });
  await fs.mkdir(extractDir, { recursive: true });
  await execFileAsync("unzip", ["-q", "-o", zipPath, "-d", extractDir]);
}
