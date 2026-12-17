#!/usr/bin/env python3
import subprocess
import sys


EXCLUDED = {b"config.toml", b".github/workflows/octoconda.yaml"}


def git(*args: str, input: bytes | None = None) -> bytes:
    return subprocess.run(["git", *args], input=input, check=True, capture_output=True).stdout


def tracked_paths(revision: str) -> set[bytes]:
    return set(git("ls-tree", "-rz", "--name-only", revision).split(b"\0")) - {b""}


def main() -> None:
    upstream = sys.argv[1]
    base = git("merge-base", "HEAD", upstream).decode().strip()
    paths = sorted((tracked_paths(base) | tracked_paths(upstream)) - EXCLUDED)
    patch = git("diff", "--binary", "--no-ext-diff", "HEAD", upstream, "--", *[p.decode() for p in paths])
    if patch:
        git("apply", "--index", input=patch)


if __name__ == "__main__":
    main()
