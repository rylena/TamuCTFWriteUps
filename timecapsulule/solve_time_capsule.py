#!/usr/bin/env python3

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from datetime import datetime
from pathlib import Path


def extract_tar_to_image(path: Path, temp_dir: Path) -> Path:
    with tarfile.open(path, "r:gz") as tar:
        tar.extractall(temp_dir, filter="data")

    images = sorted(temp_dir.rglob("*.img"))
    if len(images) != 1:
        raise RuntimeError(f"expected exactly one .img in archive, found {len(images)}")
    return images[0]


def extract_image_with_7z(path: Path, temp_dir: Path) -> Path:
    seven_zip = shutil.which("7z")
    if not seven_zip:
        raise RuntimeError("7z is required to extract the ext4 image")

    output_dir = temp_dir / "image_extract"
    output_dir.mkdir(parents=True, exist_ok=True)

    cmd = [seven_zip, "x", "-y", str(path), f"-o{output_dir}"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"7z extraction failed:\n{result.stderr or result.stdout}")

    return output_dir


def collect_memory_files(root: Path) -> list[Path]:
    pattern = re.compile(r"^memory_(\d+)\.[A-Za-z0-9]+$")
    files = [
        p
        for p in root.rglob("memory_*")
        if p.is_file() and pattern.fullmatch(p.name)
    ]

    def sort_key(path: Path) -> int:
        match = pattern.fullmatch(path.name)
        assert match is not None
        return int(match.group(1))

    files.sort(key=sort_key)
    return files


def decode_flag(files: list[Path]) -> tuple[str, list[tuple[str, str, int, str]]]:
    rows: list[tuple[str, str, int, str]] = []
    chars: list[str] = []

    for path in files:
        ts = datetime.fromtimestamp(path.stat().st_mtime)
        seconds = ts.minute * 60 + ts.second
        char = chr(seconds)
        rows.append((path.name, ts.strftime("%H:%M:%S"), seconds, char))
        chars.append(char)

    return "".join(chars), rows


def resolve_input(path: Path, temp_dir: Path) -> Path:
    if path.is_dir():
        return path

    if path.suffixes[-2:] == [".tar", ".gz"]:
        image = extract_tar_to_image(path, temp_dir)
        return extract_image_with_7z(image, temp_dir)

    if path.suffix == ".img":
        return extract_image_with_7z(path, temp_dir)

    raise RuntimeError(f"unsupported input type: {path}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Recover the TAMUctf time-capsule flag from file mtimes."
    )
    parser.add_argument(
        "target",
        help="Path to time-capsule.tar.gz, time-capsule.img, or a directory with memory_* files",
    )
    args = parser.parse_args()

    target = Path(args.target).expanduser().resolve()
    if not target.exists():
        print(f"[-] Target does not exist: {target}", file=sys.stderr)
        return 1

    with tempfile.TemporaryDirectory(prefix="time_capsule_") as temp_name:
        temp_dir = Path(temp_name)
        search_root = resolve_input(target, temp_dir)
        files = collect_memory_files(search_root)

        if not files:
            print("[-] No memory_* files found", file=sys.stderr)
            return 1

        flag, rows = decode_flag(files)

        print(f"[+] Found {len(files)} memory files")
        for name, timestamp, seconds, char in rows:
            print(f"{name:<16} {timestamp}  {seconds:>3}  {char}")

        print(f"\n[+] Flag: {flag}")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
