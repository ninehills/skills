#!/usr/bin/env python3
"""Mirror root skill directories into .plugins/<name>/skills/<name>/."""

from __future__ import annotations

import argparse
import fnmatch
import os
import pathlib
import stat
import sys

IGNORED_DIRS = {"node_modules", "__pycache__", ".git"}
IGNORED_FILES = {".DS_Store", "Thumbs.db"}
IGNORED_PATTERNS = ("*.tmp", "*.pyc", "*.pyo")


def should_skip(name: str, is_dir: bool) -> bool:
    if is_dir and name in IGNORED_DIRS:
        return True
    if not is_dir and name in IGNORED_FILES:
        return True
    return any(fnmatch.fnmatch(name, pat) for pat in IGNORED_PATTERNS)


def discover_plugins(repo: pathlib.Path) -> list[str]:
    plugins_dir = repo / ".plugins"
    return sorted(
        entry.name
        for entry in plugins_dir.iterdir()
        if entry.is_dir() and (entry / "plugin.json").is_file()
    )


def collect_files(root: pathlib.Path) -> dict[str, tuple[bytes, bool]]:
    files: dict[str, tuple[bytes, bool]] = {}
    for cur_dir, dir_names, file_names in os.walk(root, followlinks=False):
        dir_names[:] = sorted(d for d in dir_names if not should_skip(d, True))
        for fname in sorted(file_names):
            if should_skip(fname, False):
                continue
            fpath = pathlib.Path(cur_dir) / fname
            rel = fpath.relative_to(root).as_posix()
            mode = fpath.lstat().st_mode
            if stat.S_ISLNK(mode):
                raise RuntimeError(f"Symlink not supported in skill mirror: {fpath}")
            files[rel] = (fpath.read_bytes(), bool(mode & stat.S_IXUSR))
    return files


def sync_plugin(repo: pathlib.Path, name: str, check_only: bool) -> list[str]:
    src = repo / name
    dst = repo / ".plugins" / name / "skills" / name
    if not src.is_dir() or src.is_symlink():
        return [f"{name}: source directory missing or is a symlink ({src})"]

    src_files = collect_files(src)
    dst_files = collect_files(dst) if dst.is_dir() else {}
    diffs: list[str] = []

    for rel, (content, is_exec) in src_files.items():
        if dst_files.get(rel) != (content, is_exec):
            diffs.append(f"{name}: out of sync -> {rel}")
            if not check_only:
                target = dst / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)
                target.chmod(0o755 if is_exec else 0o644)

    for rel in sorted(set(dst_files) - set(src_files)):
        diffs.append(f"{name}: extra file in mirror -> {rel}")
        if not check_only:
            (dst / rel).unlink(missing_ok=True)

    if not check_only and dst.is_dir():
        for cur_dir, _, _ in os.walk(dst, topdown=False):
            p = pathlib.Path(cur_dir)
            if p != dst and not any(p.iterdir()):
                p.rmdir()

    return diffs


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify mirrors match root skill directories without modifying files.",
    )
    args = parser.parse_args()

    repo = pathlib.Path(__file__).resolve().parent.parent
    all_diffs: list[str] = []
    for name in discover_plugins(repo):
        all_diffs.extend(sync_plugin(repo, name, args.check))

    if args.check and all_diffs:
        for msg in all_diffs:
            print(msg, file=sys.stderr)
        return 1
    if not args.check:
        # Remove empty directories left after check or cleanups
        for name in discover_plugins(repo):
            dst = repo / ".plugins" / name / "skills" / name
            if dst.is_symlink():
                dst.unlink()
        print(f"Synced {len(discover_plugins(repo))} plugins cleanly.")
    else:
        print(f"Verified {len(discover_plugins(repo))} plugins in sync.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
