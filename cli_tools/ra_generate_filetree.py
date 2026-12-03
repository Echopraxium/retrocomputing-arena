#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ra_generate_filetree.py — generates RA_FileTree.md from `git ls-files`.

Transposed from `ld_generate_filetree.py` (Layout Designer). Same principle:
the resident tree of the Claude project is rebuilt from the EXACT tracked paths,
never from an os.walk of the disk.

Output: docs/reboot-kit/RA_FileTree.md (resident corpus of the Claude project).

Why `git ls-files` and NOT an os.walk of the disk:
the local disk (Windows especially) may differ in CASE from what is really tracked.
GitHub raw is case-sensitive: reading the disk produces 404 URLs. `git ls-files`
gives the EXACT repository paths and leaves out everything git-ignored.

Normally run by the GitHub Action .github/workflows/filetree.yml on every push to
main (lazy loading: the Claude project fetches the tree from HEAD, so it must never
drift). Run it by hand only to preview, or with --check to see whether it is stale.

Usage (from the repository root):
    python cli_tools/ra_generate_filetree.py           # rewrite RA_FileTree.md
    python cli_tools/ra_generate_filetree.py --check   # exit 1 if it is out of date
"""

import argparse
import os
import subprocess
import sys

REPO_URL = "https://raw.githubusercontent.com/Echopraxium/retrocomputing-arena/main/"

# CANONICAL location in the repository.
TREE_OUTPUT = "docs/reboot-kit/RA_FileTree.md"

# ---------------------------------------------------------------- exclusions
EXCLUDED_PATH_SEGMENTS = {".git", "_archives", "api_key"}
EXCLUDED_EXTENSIONS = {".api_key"}
EXCLUDED_NAME_PATTERNS = ["apik"]          # belt against leaking secrets

# Folders folded into a simple count in the tree (bulky noise).
COLLAPSED_DIRS = {"__pycache__", ".pytest_cache", "fp-info-cache"}

# AUTHORITY files (★): read them on HEAD, never from memory.
AUTHORITY_FILES = {
    "docs/ROADMAP.md",
    "docs/reboot-kit/RA_Workflow.md",
    "platforms/z80/builds/breadboard-v1/docs/WIRING.md",
    "platforms/z80/builds/breadboard-v1/hardware/kicad/gen.py",
    "platforms/z80/builds/breadboard-v1/firmware/counter_hex_595/counter_hex_595.asm",
    "platforms/z80/builds/breadboard-v1/firmware/max7219_panel/max7219_panel.asm",
}

# Short tags appended to some file types, to tell what a binary is at a glance.
TAGS = {".bin": "EEPROM image", ".pdf": "PDF", ".kicad_sch": "KiCad schematic"}


def is_secret_like(fname: str) -> bool:
    ext = "." + fname.rsplit(".", 1)[-1].lower() if "." in fname else ""
    if ext in EXCLUDED_EXTENSIONS:
        return True
    return any(pat in fname.lower() for pat in EXCLUDED_NAME_PATTERNS)


def list_tracked():
    try:
        raw = subprocess.check_output(
            ["git", "-c", "core.quotepath=off", "ls-files", "-z"],
            text=True, encoding="utf-8")
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"\n❌ `git ls-files` failed: {e}")
        print("   Run this script from the root of the git repository.")
        sys.exit(1)
    return [p for p in raw.split("\0") if p.strip()]


def keep_for_tree(path: str) -> bool:
    segments = path.split("/")
    if is_secret_like(segments[-1]):
        return False
    if any(seg in EXCLUDED_PATH_SEGMENTS for seg in segments[:-1]):
        return False
    return True


# ------------------------------------------------------------------- the tree
def build_tree(paths):
    """Builds a nested dict {dir: {...}, '__files__': [names]}."""
    root = {}
    for p in paths:
        parts = p.split("/")
        node = root
        for d in parts[:-1]:
            node = node.setdefault(d, {})
        node.setdefault("__files__", []).append(parts[-1])
    return root


def count_entries(node):
    n = len(node.get("__files__", []))
    for k, v in node.items():
        if k != "__files__":
            n += count_entries(v)
    return n


def render_tree(node, prefix_path="", indent=0, out=None):
    out = out if out is not None else []
    pad = "  " * indent
    for name in sorted((k for k in node if k != "__files__"), key=str.lower):
        child = node[name]
        if name in COLLAPSED_DIRS:
            out.append(f"{pad}- **{name}/** _(collapsed, {count_entries(child)} entries)_")
            continue
        out.append(f"{pad}- **{name}/**")
        render_tree(child, f"{prefix_path}{name}/", indent + 1, out)
    for fname in sorted(node.get("__files__", []), key=str.lower):
        full = f"{prefix_path}{fname}"
        star = " ★" if full in AUTHORITY_FILES else ""
        ext = os.path.splitext(fname)[1].lower()
        tag = f" _({TAGS[ext]})_" if ext in TAGS else ""
        out.append(f"{pad}- {fname}{star}{tag}")
    return out


def render(paths):
    kept = sorted(p for p in paths if keep_for_tree(p))
    body = render_tree(build_tree(kept))
    header = (
        "# Retrocomputing Arena — Repository File Tree\n\n"
        f"*Generated from `git ls-files` ({len(kept)} tracked files). "
        "★ = live authority file (roadmap, workflow, validated wiring, connection table, "
        "firmware source — read it from HEAD, never recite from memory). "
        f"Raw URL of any path: `{REPO_URL}<path>`. "
        "Regenerated automatically on every push to `main` by the GitHub Action "
        "`.github/workflows/filetree.yml` (script: `cli_tools/ra_generate_filetree.py`) — "
        "never edit it by hand, and fetch it from HEAD rather than keeping a copy.*\n\n"
    )
    return kept, header + "\n".join(body) + "\n"


def write_tree(paths, outfile=TREE_OUTPUT):
    kept, text = render(paths)
    missing = sorted(a for a in AUTHORITY_FILES if a not in kept)
    parent = os.path.dirname(outfile)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(outfile, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"✅ {outfile} — {len(kept)} files, {text.count(chr(10))} lines")
    for m in missing:
        print(f"⚠️  authority file not tracked (renamed or not committed yet?): {m}")
    return kept


def main():
    ap = argparse.ArgumentParser(description=f"Generates {TREE_OUTPUT} from git ls-files.")
    ap.add_argument("--out", metavar="PATH", help=f"output path (default: {TREE_OUTPUT})")
    ap.add_argument("--check", action="store_true",
                    help="do not write; exit 1 if the file tree is out of date")
    args = ap.parse_args()

    if not os.path.isdir(".git"):
        print("❌ Run this script from the ROOT of the repository (no .git here).")
        sys.exit(1)

    paths = list_tracked()
    if args.check:
        outfile = args.out or TREE_OUTPUT
        _, text = render(paths)
        try:
            current = open(outfile, encoding="utf-8").read()
        except FileNotFoundError:
            current = ""
        if current == text:
            print(f"✅ {outfile} is up to date.")
            sys.exit(0)
        print(f"❌ {outfile} is out of date (the GitHub Action regenerates it on push).")
        sys.exit(1)

    print("=" * 60)
    print(f"Source: git ls-files — {len(paths)} tracked files")
    print("=" * 60)

    write_tree(paths, args.out or TREE_OUTPUT)

    print("\nℹ️  On GitHub, the Action .github/workflows/filetree.yml does this on every push.")


if __name__ == "__main__":
    main()
