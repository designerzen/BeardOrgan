#!/usr/bin/env python3
"""Bundle Beard Organ firmware into single-file scripts for python.microbit.org & .hex builds.

Usage:
  python tools/bundle.py                 # Build dist/hat_standalone.py & dist/receiver_standalone.py
  python tools/bundle.py --compact       # Strip comments/blank lines (ideal for micro:bit V1 flash)
  python tools/bundle.py --presets       # Also build all JSON presets in firmware/presets/
  python tools/bundle.py --all           # Build standard, compact V1, and all presets
"""

from pathlib import Path
import io
import json
import re
import sys
import tokenize

ROOT = Path(__file__).resolve().parent.parent
PROTO_PATH = ROOT / "firmware" / "shared" / "midi_proto.py"
HAT_SRC = ROOT / "firmware" / "hat" / "main.py"
RX_SRC = ROOT / "firmware" / "receiver" / "main.py"
PRESETS_DIR = ROOT / "firmware" / "presets"
DIST_DIR = ROOT / "dist"

IMPORT_RE = re.compile(
    r"^from\s+midi_proto\s+import\s+(?:\([^)]*\)|[^\n]+)\n?",
    re.MULTILINE,
)


def strip_comments(source: str) -> str:
    """Safely minify Python source for micro:bit V1/V2 ~28 KB flash filesystem.

    Uses Python's stdlib tokenize module to strip comments, docstrings, blank
    lines, and collapse 4-space indentation to 1-space without breaking strings.
    """
    out_lines = []
    cur_tokens = []
    indent_level = 0
    prev_toktype = tokenize.INDENT

    for tok in tokenize.generate_tokens(io.StringIO(source).readline):
        ttype, tstr, _start, _end, _line = tok
        if ttype == tokenize.COMMENT:
            continue
        if ttype == tokenize.STRING and prev_toktype in (tokenize.INDENT, tokenize.NEWLINE, tokenize.NL):
            # Standalone docstring expression statement -> skip
            continue
        if ttype == tokenize.INDENT:
            indent_level += 1
            prev_toktype = ttype
            continue
        if ttype == tokenize.DEDENT:
            indent_level = max(0, indent_level - 1)
            prev_toktype = ttype
            continue
        if ttype in (tokenize.NEWLINE, tokenize.NL):
            if cur_tokens:
                line_text = "".join(cur_tokens).strip()
                if line_text:
                    out_lines.append((" " * indent_level) + line_text)
                cur_tokens = []
            prev_toktype = ttype
            continue
        if ttype == tokenize.ENDMARKER:
            break

        # Preserve spaces only where syntactically needed between adjacent word/num tokens
        if cur_tokens:
            prev = cur_tokens[-1]
            need_space = (
                (prev[-1].isalnum() or prev[-1] == "_")
                and (tstr[0].isalnum() or tstr[0] == "_")
            ) or prev in ("return", "import", "from", "def", "class", "if", "elif", "while", "for", "in", "not", "and", "or", "as", "raise", "except", "is", "del", "yield", "lambda", "global", "nonlocal", "assert") or tstr in ("in", "not", "and", "or", "is", "if", "else", "for", "as")
            if need_space:
                cur_tokens.append(" ")
        cur_tokens.append(tstr)
        prev_toktype = ttype

    return "\n".join(out_lines) + "\n"


def format_py_literal(val) -> str:
    if isinstance(val, bool):
        return "True" if val else "False"
    if isinstance(val, (int, float)):
        return repr(val)
    if isinstance(val, str):
        return repr(val)
    if isinstance(val, dict):
        return repr(val)
    raise TypeError(f"Unsupported override value: {val!r}")


def apply_overrides(source: str, overrides: dict) -> str:
    """Patch top-level UPPERCASE configuration constants in bundled source."""
    patched = source
    for key, val in overrides.items():
        lit = format_py_literal(val)
        pattern = re.compile(rf"^({re.escape(key)}\s*=\s*)([^#\n]+)(.*)$", re.MULTILINE)
        if not pattern.search(patched):
            raise RuntimeError(f"Override key {key!r} not found in firmware source")
        patched = pattern.sub(lambda m: f"{m.group(1)}{lit}{m.group(3)}", patched, count=1)
    return patched


def render_bundle(
    src_path: Path,
    proto_text: str,
    compact: bool = False,
    overrides: dict | None = None,
    banner: str | None = None,
) -> str:
    src_text = src_path.read_text(encoding="utf-8")
    inlined_block = (
        "# =====================================================================\n"
        "# INLINED SHARED PROTOCOL (from firmware/shared/midi_proto.py)\n"
        "# =====================================================================\n\n"
        + proto_text.strip()
        + "\n\n"
    )
    if not IMPORT_RE.search(src_text):
        raise RuntimeError(f"Could not find 'from midi_proto import ...' in {src_path}")

    bundled = IMPORT_RE.sub(lambda _m: inlined_block, src_text, count=1)
    if overrides:
        bundled = apply_overrides(bundled, overrides)
    if compact:
        bundled = strip_comments(bundled)

    header = (
        f"# AUTO-GENERATED STANDALONE BUILD from {src_path.relative_to(ROOT).as_posix()}\n"
        + (f"# Preset: {banner}\n" if banner else "")
        + "# Paste directly into https://python.microbit.org/ or flash with uflash/Thonny.\n\n"
    )
    return header + bundled


def write_bundle(text: str, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(text, encoding="utf-8")
    print(f"Wrote {out_path.relative_to(ROOT).as_posix()} ({out_path.stat().st_size} bytes)")


def build_presets(proto_text: str, also_compact: bool = False) -> None:
    if not PRESETS_DIR.exists():
        return
    for pfile in sorted(PRESETS_DIR.glob("*.json")):
        cfg = json.loads(pfile.read_text(encoding="utf-8"))
        name = cfg["name"]
        target = cfg["target"]
        overrides = cfg.get("overrides", {})
        src = HAT_SRC if target == "hat" else RX_SRC

        text = render_bundle(src, proto_text, compact=False, overrides=overrides, banner=name)
        write_bundle(text, DIST_DIR / "presets" / f"beard-organ-{name}.py")

        if also_compact:
            ctext = render_bundle(src, proto_text, compact=True, overrides=overrides, banner=name)
            write_bundle(ctext, DIST_DIR / "compact" / f"beard-organ-{name}.py")


def main() -> None:
    args = set(sys.argv[1:])
    build_all = "--all" in args
    compact = "--compact" in args
    presets = "--presets" in args or build_all

    proto_text = PROTO_PATH.read_text(encoding="utf-8")

    # Primary standalone builds
    write_bundle(render_bundle(HAT_SRC, proto_text, compact=compact), DIST_DIR / "hat_standalone.py")
    write_bundle(render_bundle(RX_SRC, proto_text, compact=compact), DIST_DIR / "receiver_standalone.py")

    if build_all:
        write_bundle(render_bundle(HAT_SRC, proto_text, compact=True), DIST_DIR / "compact" / "hat_compact.py")
        write_bundle(render_bundle(RX_SRC, proto_text, compact=True), DIST_DIR / "compact" / "receiver_compact.py")

    if presets:
        build_presets(proto_text, also_compact=build_all)


if __name__ == "__main__":
    main()
