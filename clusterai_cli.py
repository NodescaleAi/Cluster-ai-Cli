#!/usr/bin/env python3
"""Cluster AI command-line interface for Termux."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

VERSION = "0.1.0"


def core_dir() -> Path:
    configured = os.environ.get("CLUSTERAI_CORE_DIR")
    if configured:
        return Path(configured).expanduser()
    prefix = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr"))
    packaged = prefix / "share" / "clusterai"
    if (packaged / "chat.py").is_file():
        return packaged
    return Path.home() / "Cluster-ai"


def checkpoint_path() -> Path:
    configured = os.environ.get("CLUSTERAI_CHECKPOINT")
    if configured:
        return Path(configured).expanduser()
    return Path.home() / ".clusterai" / "cluster_ai.pt"


def doctor() -> int:
    core = core_dir()
    checkpoint = checkpoint_path()
    print("Cluster AI CLI doctor")
    print(f"CLI version: {VERSION}")
    print(f"Python: {sys.version.split()[0]}")
    print(f"Core directory: {core}")
    print(f"Checkpoint: {checkpoint}")

    problems = []
    if not (core / "chat.py").is_file():
        problems.append("chat.py not found in core directory")
    if not (core / "cluster_ai" / "model.py").is_file():
        problems.append("cluster_ai/model.py not found in core directory")

    try:
        import torch  # noqa: F401
        print("PyTorch: available")
    except Exception as exc:
        print(f"PyTorch: unavailable ({exc.__class__.__name__})")
        problems.append("a compatible PyTorch runtime is required for inference")

    if checkpoint.is_file():
        print(f"Checkpoint: found ({checkpoint.stat().st_size} bytes)")
    else:
        print("Checkpoint: missing")
        problems.append("trained checkpoint not found")

    if problems:
        print("\nNot ready:")
        for item in problems:
            print(f"  - {item}")
        return 1
    print("\nAll local checks passed. This does not measure model quality.")
    return 0


def run_chat(extra_args: list[str]) -> int:
    core = core_dir()
    runner = core / "chat.py"
    if not runner.is_file():
        print("Cluster AI core source was not found.", file=sys.stderr)
        print("Clone https://github.com/NodescaleAi/Cluster-ai and set CLUSTERAI_CORE_DIR.", file=sys.stderr)
        return 2

    command = [sys.executable, str(runner)]
    if "--checkpoint" not in extra_args:
        command += ["--checkpoint", str(checkpoint_path())]
    command += extra_args
    try:
        return subprocess.call(command, cwd=str(core))
    except KeyboardInterrupt:
        print("\nCluster AI session ended.")
        return 130


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="clusterai",
        description="Terminal interface for the original Cluster AI model.",
    )
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("chat", help="start an interactive model chat")
    sub.add_parser("doctor", help="check local runtime and model files")
    sub.add_parser("version", help="show CLI version")
    return parser


def main(argv: list[str] | None = None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments and arguments[0] == "--doctor":
        arguments[0] = "doctor"
    elif arguments and arguments[0] == "--version":
        arguments[0] = "version"

    args, remainder = build_parser().parse_known_args(arguments)
    if args.command == "doctor":
        return doctor()
    if args.command == "version":
        print(f"Cluster AI CLI {VERSION}")
        return 0
    if args.command in (None, "chat"):
        if args.command == "chat" and remainder and remainder[0] == "--":
            remainder = remainder[1:]
        return run_chat(remainder)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
