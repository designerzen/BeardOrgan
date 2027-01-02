#!/usr/bin/env python3
"""Stage release artifacts, SHA-256 manifest, zip bundle, and GitHub Pages _site/."""

from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parent.parent
ARTIFACTS = ROOT / "artifacts"
SITE = ROOT / "_site"
DIST = ROOT / "dist"
DOCS = ROOT / "docs"
WEB = ROOT / "web"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def run_bundler() -> None:
    subprocess.run([sys.executable, str(ROOT / "tools" / "bundle.py"), "--all"], check=True)
    subprocess.run([sys.executable, str(ROOT / "tools" / "generate_manufacturing.py")], check=True)


def stage_artifacts() -> dict:
    py_dir = ARTIFACTS / "python"
    schem_dir = ARTIFACTS / "schematics"
    hex_dir = ARTIFACTS / "hex"
    py_dir.mkdir(parents=True, exist_ok=True)
    schem_dir.mkdir(parents=True, exist_ok=True)
    hex_dir.mkdir(parents=True, exist_ok=True)

    # Copy Python bundles
    for src in [DIST / "hat_standalone.py", DIST / "receiver_standalone.py"]:
        shutil.copy2(src, py_dir / src.name)
    if (DIST / "presets").exists():
        for src in sorted((DIST / "presets").glob("*.py")):
            shutil.copy2(src, py_dir / src.name)
    if (DIST / "compact").exists():
        compact_out = py_dir / "v1-compact"
        compact_out.mkdir(exist_ok=True)
        for src in sorted((DIST / "compact").glob("*.py")):
            shutil.copy2(src, compact_out / src.name)

    # Copy SVG diagrams (PNGs may already be rendered into artifacts/schematics by CI)
    for svg in sorted((DOCS / "diagrams").glob("*.svg")):
        shutil.copy2(svg, schem_dir / svg.name)

    # Build manifest across all artifacts
    entries = []
    checksum_lines = []
    for folder, category in (
        (hex_dir, "firmware-hex"),
        (py_dir, "firmware-python"),
        (schem_dir, "schematics"),
    ):
        for p in sorted(folder.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(ARTIFACTS).as_posix()
            digest = sha256_file(p)
            entries.append({
                "path": rel,
                "name": p.name,
                "category": category,
                "bytes": p.stat().st_size,
                "sha256": digest,
            })
            checksum_lines.append(f"{digest}  {rel}")

    # Package dedicated factory manufacturing ZIP (Gerbers, BOM/CPL, KiCad, STLs, SCAD, RFQ, QC SOP)
    mfg_dir = ROOT / "manufacturing"
    mfg_zip = ARTIFACTS / "beard-organ-manufacturing-pack.zip"
    if mfg_dir.exists():
        with zipfile.ZipFile(mfg_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for p in sorted(mfg_dir.rglob("*")):
                if p.is_file():
                    zf.write(p, arcname=p.relative_to(ROOT).as_posix())
        mfg_digest = sha256_file(mfg_zip)
        entries.append({
            "path": mfg_zip.name,
            "name": mfg_zip.name,
            "category": "manufacturing",
            "bytes": mfg_zip.stat().st_size,
            "sha256": mfg_digest,
        })
        checksum_lines.append(f"{mfg_digest}  {mfg_zip.name}")
        print(f"Packaged {mfg_zip.relative_to(ROOT)} ({mfg_zip.stat().st_size} bytes)")

    manifest = {
        "project": "Beard Organ",
        "version": os.environ.get("GITHUB_REF_NAME", "dev"),
        "commit": os.environ.get("GITHUB_SHA", "local")[:12],
        "built_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "artifact_count": len(entries),
        "artifacts": entries,
    }

    (ARTIFACTS / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (ARTIFACTS / "SHA256SUMS.txt").write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")

    # Package complete release zip
    zip_path = ARTIFACTS / "beard-organ-complete.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for item in entries:
            zf.write(ARTIFACTS / item["path"], arcname=item["path"])
        zf.write(ARTIFACTS / "manifest.json", arcname="manifest.json")
        zf.write(ARTIFACTS / "SHA256SUMS.txt", arcname="SHA256SUMS.txt")
        zf.write(ROOT / "README.md", arcname="README.md")
        # Keep the README artwork and relative diagram links usable offline.
        for asset in ("beard-organ.svg", "hat.svg", "awesomething-logo.svg"):
            zf.write(WEB / asset, arcname=f"web/{asset}")
        for diagram in sorted((DOCS / "diagrams").glob("*.svg")):
            zf.write(diagram, arcname=f"docs/diagrams/{diagram.name}")
        for doc in sorted(DOCS.rglob("*.md")):
            zf.write(doc, arcname=f"docs/{doc.relative_to(DOCS).as_posix()}")
        if (ROOT / "integrations").exists():
            for cfg in sorted((ROOT / "integrations").rglob("*")):
                if cfg.is_file():
                    zf.write(cfg, arcname=cfg.relative_to(ROOT).as_posix())
        zf.write(ROOT / "tools" / "usb_midi_bridge.py", arcname="tools/usb_midi_bridge.py")

    print(f"Packaged {zip_path.relative_to(ROOT)} ({zip_path.stat().st_size} bytes, {len(entries)} artifacts)")
    return manifest


def stage_site(manifest: dict) -> None:
    if SITE.exists():
        shutil.rmtree(SITE)
    shutil.copytree(WEB, SITE)

    # Copy diagrams, docs, firmware downloads, and manifest into _site/assets/
    assets = SITE / "assets"
    shutil.copytree(DOCS / "diagrams", assets / "diagrams", dirs_exist_ok=True)
    shutil.copytree(ARTIFACTS / "python", assets / "python", dirs_exist_ok=True)
    if (ARTIFACTS / "hex").exists():
        shutil.copytree(ARTIFACTS / "hex", assets / "hex", dirs_exist_ok=True)
    if (ARTIFACTS / "schematics").exists():
        shutil.copytree(ARTIFACTS / "schematics", assets / "schematics", dirs_exist_ok=True)
    if (ARTIFACTS / "beard-organ-complete.zip").exists():
        shutil.copy2(ARTIFACTS / "beard-organ-complete.zip", assets / "beard-organ-complete.zip")
    if (ARTIFACTS / "beard-organ-manufacturing-pack.zip").exists():
        shutil.copy2(ARTIFACTS / "beard-organ-manufacturing-pack.zip", assets / "beard-organ-manufacturing-pack.zip")
    if (ROOT / "manufacturing" / "harness" / "harness-drawing.svg").exists():
        shutil.copy2(
            ROOT / "manufacturing" / "harness" / "harness-drawing.svg",
            assets / "diagrams" / "harness-drawing.svg",
        )
    shutil.copy2(ARTIFACTS / "manifest.json", assets / "manifest.json")
    shutil.copy2(ARTIFACTS / "SHA256SUMS.txt", assets / "SHA256SUMS.txt")

    # Embed raw preset JSONs & HarmonEasy integration profile for the web configurator
    shutil.copytree(ROOT / "firmware" / "presets", assets / "presets", dirs_exist_ok=True)
    if (ROOT / "integrations" / "harmoneasy").exists():
        shutil.copytree(ROOT / "integrations" / "harmoneasy", assets / "integrations", dirs_exist_ok=True)

    # Ensure GitHub Pages serves dotfiles/raw assets cleanly without Jekyll interference
    (SITE / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Staged GitHub Pages site at {SITE.relative_to(ROOT)} ({manifest['artifact_count']} artifacts linked)")


def main() -> None:
    run_bundler()
    manifest = stage_artifacts()
    stage_site(manifest)


if __name__ == "__main__":
    main()
