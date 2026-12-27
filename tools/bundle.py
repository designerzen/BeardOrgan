#!/usr/bin/env python3
"""Bundle Beard Organ firmware into single-file scripts for python.microbit.org & .hex builds.

Usage:
  python tools/bundle.py                 # Build dist/hat_standalone.py & dist/receiver_standalone.py
  python tools/bundle.py --compact       # Strip comments/blank lines (ideal for micro:bit V1 flash)
  python tools/bundle.py --presets       # Also build all JSON presets in firmware/presets/
  python tools/bundle.py --all           # Build standard, compact V1, and all presets
"""

from pathlib import Path
import ast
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


def fold_constants(source: str) -> str:
    """Inline immutable top-level UPPERCASE scalar constants (int/float/bool/str) in compact builds."""
    tree = ast.parse(source)
    consts = {}
    const_lines = set()
    for node in tree.body:
        if (
            isinstance(node, ast.Assign)
            and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name)
        ):
            name = node.targets[0].id
            if not (name.isupper() and len(name) >= 3):
                continue
            # Evaluate simple literal or unary negative literal (-1, -40)
            val_node = node.value
            val = None
            if isinstance(val_node, ast.Constant) and isinstance(val_node.value, (int, float, bool, str)):
                val = val_node.value
            elif (
                isinstance(val_node, ast.UnaryOp)
                and isinstance(val_node.op, ast.USub)
                and isinstance(val_node.operand, ast.Constant)
                and isinstance(val_node.operand.value, (int, float))
            ):
                val = -val_node.operand.value
            elif isinstance(val_node, ast.Name) and val_node.id in consts:
                val = consts[val_node.id]
            if val is not None:
                consts[name] = val
                for ln in range(node.lineno, (node.end_lineno or node.lineno) + 1):
                    const_lines.add(ln)

    if not consts:
        return source

    # Drop folded assignment lines, then replace NAME tokens safely via tokenize
    kept_lines = [
        line for idx, line in enumerate(source.splitlines(), start=1) if idx not in const_lines
    ]
    cleaned = "\n".join(kept_lines) + "\n"

    out_tokens = []
    prev_tok = None
    for tok in tokenize.generate_tokens(io.StringIO(cleaned).readline):
        ttype, tstr, start, end, line = tok
        if (
            ttype == tokenize.NAME
            and tstr in consts
            and not (prev_tok and prev_tok.string == ".")
        ):
            tstr = repr(consts[tstr])
        out_tokens.append((ttype, tstr))
        prev_tok = tok
    return tokenize.untokenize(out_tokens)


def strip_comments(source: str) -> str:
    """Safely minify Python source for micro:bit V1/V2 20 KB flash filesystem.

    Folds immutable scalar constants, strips comments/docstrings/blank lines,
    collapses multi-line parenthesized expressions, shortens `self` -> `s`,
    and joins simple single-statement suites onto one line.
    """
    source = fold_constants(source)
    out_lines = []
    cur_tokens = []
    indent_level = 0
    paren_depth = 0
    prev_toktype = tokenize.INDENT

    keywords = {
        "return", "import", "from", "def", "class", "if", "elif", "else",
        "while", "for", "in", "not", "and", "or", "as", "raise", "except",
        "is", "del", "yield", "lambda", "global", "nonlocal", "assert", "pass",
    }

    for tok in tokenize.generate_tokens(io.StringIO(source).readline):
        ttype, tstr, _start, _end, _line = tok
        if ttype == tokenize.COMMENT:
            continue
        if ttype == tokenize.STRING and prev_toktype in (tokenize.INDENT, tokenize.NEWLINE, tokenize.NL):
            continue
        if ttype == tokenize.INDENT:
            indent_level += 1
            prev_toktype = ttype
            continue
        if ttype == tokenize.DEDENT:
            indent_level = max(0, indent_level - 1)
            prev_toktype = ttype
            continue
        if ttype == tokenize.NL:
            if paren_depth > 0:
                continue
            prev_toktype = ttype
            continue
        if ttype == tokenize.NEWLINE:
            if cur_tokens:
                line_text = "".join(cur_tokens).strip()
                if line_text:
                    out_lines.append((indent_level, line_text))
                cur_tokens = []
            prev_toktype = ttype
            continue
        if ttype == tokenize.ENDMARKER:
            break

        if ttype == tokenize.NAME and tstr == "self":
            tstr = "s"

        if ttype == tokenize.OP:
            if tstr in "([{":
                paren_depth += 1
            elif tstr in ")]}":
                paren_depth = max(0, paren_depth - 1)

        if cur_tokens:
            prev = cur_tokens[-1]
            need_space = (
                ((prev[-1].isalnum() or prev[-1] == "_") and (tstr[0].isalnum() or tstr[0] == "_"))
                or (prev in keywords and tstr not in (":", ",", ")", "]", "}"))
                or (tstr in keywords and prev not in ("(", "[", "{", ",", ":", "="))
            )
            if need_space:
                cur_tokens.append(" ")
        cur_tokens.append(tstr)
        prev_toktype = ttype

    # Collapse single-statement simple suites (e.g. `if x:` + ` return y` -> `if x:return y`)
    merged = []
    i = 0
    compound_heads = ("if ", "elif ", "else:", "for ", "while ", "try:", "except", "def ")
    while i < len(out_lines):
        ind, txt = out_lines[i]
        if (
            txt.endswith(":")
            and i + 1 < len(out_lines)
            and out_lines[i + 1][0] == ind + 1
            and not out_lines[i + 1][1].startswith(compound_heads)
            and (i + 2 >= len(out_lines) or out_lines[i + 2][0] <= ind)
            and not txt.startswith(("class ", "try:", "except"))
        ):
            merged.append((" " * ind) + txt + out_lines[i + 1][1])
            i += 2
        else:
            merged.append((" " * ind) + txt)
            i += 1

    return "\n".join(merged) + "\n"


def prune_unused_proto(proto_text: str, consumer_src: str) -> str:
    """Drop top-level proto defs/constants unused by consumer_src (for compact .hex builds)."""
    tree = ast.parse(proto_text)
    used = set(re.findall(r"\b[A-Za-z_][A-Za-z0-9_]*\b", consumer_src))

    # Iteratively include symbols referenced by kept proto definitions
    nodes = list(tree.body)
    def_map = {}
    for idx, node in enumerate(nodes):
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            def_map[node.name] = idx
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    def_map[t.id] = idx

    kept = set()
    changed = True
    while changed:
        changed = False
        for name, idx in def_map.items():
            if name in used and idx not in kept:
                kept.add(idx)
                seg = ast.get_source_segment(proto_text, nodes[idx]) or ""
                new_syms = set(re.findall(r"\b[A-Za-z_][A-Za-z0-9_]*\b", seg))
                if not new_syms.issubset(used):
                    used |= new_syms
                    changed = True

    lines = proto_text.splitlines()
    out_chunks = []
    for idx in sorted(kept):
        n = nodes[idx]
        out_chunks.append("\n".join(lines[n.lineno - 1 : n.end_lineno]))
    return "\n\n".join(out_chunks) + "\n"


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
    proto_inlined = prune_unused_proto(proto_text, src_text) if compact else proto_text
    inlined_block = (
        "# =====================================================================\n"
        "# INLINED SHARED PROTOCOL (from firmware/shared/midi_proto.py)\n"
        "# =====================================================================\n\n"
        + proto_inlined.strip()
        + "\n\n"
    )
    if not IMPORT_RE.search(src_text):
        raise RuntimeError(f"Could not find 'from midi_proto import ...' in {src_path}")

    bundled = IMPORT_RE.sub(lambda _m: inlined_block, src_text, count=1)
    if overrides:
        bundled = apply_overrides(bundled, overrides)
    if compact:
        return strip_comments(bundled)

    header = (
        f"# AUTO-GENERATED STANDALONE BUILD from {src_path.relative_to(ROOT).as_posix()}\n"
        + (f"# Preset: {banner}\n" if banner else "")
        + "# Paste directly into https://python.microbit.org/ or flash with uflash/Thonny.\n\n"
    )
    return header + bundled


def write_bundle(text: str, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="\n") as f:
        f.write(text)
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
