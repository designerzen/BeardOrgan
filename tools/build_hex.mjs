#!/usr/bin/env node
/**
 * Beard Organ Universal .hex Firmware Compiler (BBC micro:bit V1 & V2)
 *
 * Uses the official Micro:bit Educational Foundation `@microbit/microbit-fs`
 * package to inject Beard Organ Python firmware into official MicroPython V1
 * and V2 runtimes, generating drag-and-drop Universal .hex files that flash
 * onto EITHER micro:bit V1 or V2 with zero tooling!
 *
 * Usage:
 *   npm install
 *   python tools/bundle.py --all
 *   node tools/build_hex.mjs
 */

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { MicropythonFsHex, microbitBoardId } from "@microbit/microbit-fs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");
const DIST = path.join(ROOT, "dist");
const CACHE_DIR = path.join(ROOT, ".cache", "micropython-runtimes");
const OUT_DIR = path.join(ROOT, "artifacts", "hex");

const GITHUB_HEADERS = {
  "User-Agent": "beard-organ-hex-builder",
  Accept: "application/vnd.github+json",
  ...(process.env.GITHUB_TOKEN
    ? { Authorization: `Bearer ${process.env.GITHUB_TOKEN}` }
    : {}),
};

async function fetchLatestHexFromRelease(repo, cacheFilename) {
  fs.mkdirSync(CACHE_DIR, { recursive: true });
  const cachePath = path.join(CACHE_DIR, cacheFilename);
  if (fs.existsSync(cachePath) && fs.statSync(cachePath).size > 50_000) {
    console.log(`Using cached runtime: ${path.relative(ROOT, cachePath)}`);
    return fs.readFileSync(cachePath, "utf8");
  }

  const apiUrl = `https://api.github.com/repos/${repo}/releases/latest`;
  console.log(`Fetching latest release metadata from ${apiUrl}...`);
  const resp = await fetch(apiUrl, { headers: GITHUB_HEADERS });
  if (!resp.ok) {
    throw new Error(`GitHub API ${resp.status} for ${repo}: ${await resp.text()}`);
  }
  const release = await resp.json();
  const hexAsset = (release.assets || []).find(
    (a) => a.name.endsWith(".hex") && !a.name.toLowerCase().includes("universal")
  );
  if (!hexAsset) {
    throw new Error(`No .hex asset found in latest release of ${repo} (${release.tag_name})`);
  }

  console.log(`Downloading ${hexAsset.name} (${release.tag_name})...`);
  const dl = await fetch(hexAsset.browser_download_url, {
    headers: { "User-Agent": "beard-organ-hex-builder" },
  });
  if (!dl.ok) {
    throw new Error(`Failed downloading ${hexAsset.browser_download_url}: ${dl.status}`);
  }
  const hexText = await dl.text();
  fs.writeFileSync(cachePath, hexText, "utf8");
  return hexText;
}

function buildOneTarget({ name, fullPy, compactPy, v1Hex, v2Hex }) {
  const fullSrc = fs.readFileSync(fullPy, "utf8");
  const compactSrc = fs.existsSync(compactPy) ? fs.readFileSync(compactPy, "utf8") : fullSrc;
  // micro:bit V2 / Universal MicroPython flash filesystem max is 20,480 bytes;
  // use full commented source only when it fits comfortably (<18 KB), else compact.
  const v2Src = Buffer.byteLength(fullSrc, "utf8") < 18_000 ? fullSrc : compactSrc;

  // Always build V2 .hex
  const fsV2 = new MicropythonFsHex(v2Hex);
  fsV2.write("main.py", v2Src);
  const v2Out = fsV2.getIntelHex();
  const v2Path = path.join(OUT_DIR, `${name}-v2.hex`);
  fs.writeFileSync(v2Path, v2Out, "utf8");

  // Build Universal Hex (V1 + V2) using compact source
  let universalBuilt = false;
  if (v1Hex) {
    try {
      const fsUniversal = new MicropythonFsHex([
        { hex: v1Hex, boardId: microbitBoardId.V1 },
        { hex: v2Hex, boardId: microbitBoardId.V2 },
      ]);
      fsUniversal.write("main.py", compactSrc);
      const uniOut = fsUniversal.getUniversalHex();
      const uniPath = path.join(OUT_DIR, `${name}-universal.hex`);
      fs.writeFileSync(uniPath, uniOut, "utf8");
      console.log(
        `Built ${path.basename(uniPath)} (${(uniOut.length / 1024).toFixed(0)} KB, main.py=${compactSrc.length} B)`
      );
      universalBuilt = true;
    } catch (err) {
      console.warn(
        `[WARN] V1 filesystem limit exceeded for ${name} (${err.message}); keeping V2 hex.`
      );
    }
  }

  console.log(
    `Built ${path.basename(v2Path)} (${(v2Out.length / 1024).toFixed(0)} KB, main.py=${v2Src.length} B)${
      universalBuilt ? "" : " [V2-only]"
    }`
  );
}

async function main() {
  fs.mkdirSync(OUT_DIR, { recursive: true });

  // Download V2 runtime (required) and V1 runtime (optional fallback if release format changes)
  const v2Hex = await fetchLatestHexFromRelease(
    "microbit-foundation/micropython-microbit-v2",
    "micropython-v2.hex"
  );

  let v1Hex = null;
  try {
    v1Hex = await fetchLatestHexFromRelease(
      "bbcmicrobit/micropython",
      "micropython-v1.hex"
    );
  } catch (err) {
    console.warn(`[WARN] Could not fetch V1 runtime (${err.message}); building V2 .hex files only.`);
  }

  const targets = [
    {
      name: "beard-organ-hat",
      fullPy: path.join(DIST, "hat_standalone.py"),
      compactPy: path.join(DIST, "compact", "hat_compact.py"),
    },
    {
      name: "beard-organ-receiver",
      fullPy: path.join(DIST, "receiver_standalone.py"),
      compactPy: path.join(DIST, "compact", "receiver_compact.py"),
    },
  ];

  const presetsDir = path.join(DIST, "presets");
  if (fs.existsSync(presetsDir)) {
    for (const file of fs.readdirSync(presetsDir).sort()) {
      if (!file.endsWith(".py")) continue;
      const base = file.replace(/\.py$/, "");
      targets.push({
        name: base,
        fullPy: path.join(presetsDir, file),
        compactPy: path.join(DIST, "compact", file),
      });
    }
  }

  for (const t of targets) {
    if (!fs.existsSync(t.fullPy)) {
      throw new Error(`Missing bundled script ${t.fullPy}. Run 'python tools/bundle.py --all' first.`);
    }
    buildOneTarget({ ...t, v1Hex, v2Hex });
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
