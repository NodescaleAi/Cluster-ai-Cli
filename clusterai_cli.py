#!/usr/bin/env python3
"""Cluster AI CLI: interactive terminal client for the Cluster AI model."""

from __future__ import annotations

import argparse
import json
import os
import shlex
import subprocess
import sys
import time
import uuid
from pathlib import Path
from typing import Any

VERSION = "0.3.0"
APP_DIR = Path.home() / ".clusterai"
SESSIONS_DIR = APP_DIR / "sessions"
CONFIG_FILE = APP_DIR / "config.json"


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
    config = load_config()
    return Path(config.get("checkpoint", str(APP_DIR / "cluster_ai.pt"))).expanduser()


def load_config() -> dict[str, Any]:
    try:
        data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def save_config(data: dict[str, Any]) -> None:
    APP_DIR.mkdir(parents=True, exist_ok=True)
    temp = CONFIG_FILE.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    temp.replace(CONFIG_FILE)


def session_path(session_id: str) -> Path:
    safe = "".join(c for c in session_id if c.isalnum() or c in "-_")
    if not safe or safe != session_id:
        raise ValueError("Invalid session ID.")
    return SESSIONS_DIR / f"{safe}.json"


def save_session(session_id: str, messages: list[dict[str, str]], title: str) -> Path:
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
    path = session_path(session_id)
    payload = {
        "schema": 1,
        "id": session_id,
        "title": title[:80],
        "updated_at": int(time.time()),
        "messages": messages,
    }
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)
    return path


def read_session(session_id: str) -> dict[str, Any]:
    path = session_path(session_id)
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("schema") != 1 or not isinstance(payload.get("messages"), list):
        raise ValueError("Unsupported or invalid session file.")
    return payload


def list_sessions() -> list[dict[str, Any]]:
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
    items = []
    for path in SESSIONS_DIR.glob("*.json"):
        try:
            item = json.loads(path.read_text(encoding="utf-8"))
            items.append({
                "id": item.get("id", path.stem),
                "title": item.get("title", "Untitled"),
                "updated_at": item.get("updated_at", 0),
            })
        except (OSError, json.JSONDecodeError):
            continue
    return sorted(items, key=lambda x: x["updated_at"], reverse=True)


def doctor() -> int:
    core = core_dir()
    checkpoint = checkpoint_path()
    print(f"Cluster AI CLI {VERSION} · diagnostics")
    print(f"Python       {sys.version.split()[0]}")
    print(f"Core         {core}")
    print(f"Checkpoint   {checkpoint}")
    problems = []
    if not (core / "chat.py").is_file():
        problems.append("Core chat.py is missing. Clone NodescaleAi/Cluster-ai.")
    if not (core / "cluster_ai" / "model.py").is_file():
        problems.append("Core model module is missing.")
    if not checkpoint.is_file():
        problems.append("Checkpoint is missing. Train/export a compatible Cluster AI checkpoint.")
    try:
        import torch
        print(f"PyTorch      {torch.__version__}")
        print(f"Device       {'CUDA available' if torch.cuda.is_available() else 'CPU'}")
    except Exception as exc:
        problems.append(f"PyTorch unavailable ({type(exc).__name__}); inference cannot start.")
    if problems:
        print("\nNot ready:")
        for problem in problems:
            print(f"  ! {problem}")
        return 1
    print("\nLocal prerequisites found. Model quality is not assessed.")
    return 0



def native_dataset_path() -> Path:
    return core_dir() / "data" / "native" / "cluster_native_v1.jsonl"


def run_dataset_check(preflight: bool = False) -> int:
    core = core_dir()
    script_name = "native_training_preflight.py" if preflight else "audit_native_dataset.py"
    script = core / script_name
    dataset = native_dataset_path()
    if not script.is_file() or not dataset.is_file():
        print(f"Official native dataset or {script_name} is missing under {core}.", file=sys.stderr)
        return 2
    output = APP_DIR / "artifacts" / ("native_training_preflight.json" if preflight else "native_dataset_audit.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    if preflight:
        config = core / "configs" / "native_cpu.json"
        command = [sys.executable, str(script), "--dataset", str(dataset), "--config", str(config),
                   "--output", str(output), "--require-ready"]
    else:
        command = [sys.executable, str(script), "--input", str(dataset), "--output", str(output)]
    return subprocess.run(command, cwd=core, check=False).returncode


def train_native(args: argparse.Namespace) -> int:
    core = core_dir()
    script = core / "scripts" / "run_native_training.sh"
    if not script.is_file():
        print(f"Native training runner was not found: {script}", file=sys.stderr)
        return 2
    if args.max_steps is not None and args.max_steps < 1:
        print("--max-steps must be a positive integer.", file=sys.stderr)
        return 2
    env = os.environ.copy()
    env["DATASET"] = str(native_dataset_path())
    env["CONFIG"] = str(core / "configs" / "native_cpu.json")
    if args.max_steps is not None:
        env["MAX_STEPS"] = str(args.max_steps)
    print("Using the official Cluster AI native dataset (no third-party data).")
    print(f"Dataset: {native_dataset_path()}")
    print("The strict review/rights gate runs before any training begins.")
    return subprocess.run(["bash", str(script)], cwd=core, env=env, check=False).returncode


def show_sessions() -> None:
    items = list_sessions()
    if not items:
        print("No saved sessions yet.")
        return
    print("Saved sessions:")
    for item in items[:20]:
        stamp = time.strftime("%Y-%m-%d %H:%M", time.localtime(item["updated_at"]))
        print(f"  {item['id']}  {stamp}  {item['title']}")


def load_engine(args: argparse.Namespace):
    core = core_dir()
    if not (core / "chat.py").is_file():
        raise RuntimeError(
            f"Cluster AI core source was not found at {core}. Set CLUSTERAI_CORE_DIR "
            "to your cloned Cluster-ai repository."
        )
    if str(core) not in sys.path:
        sys.path.insert(0, str(core))
    try:
        import torch
        from cluster_ai.model import ClusterLanguageModel
        from cluster_ai.tokenizer import ByteTokenizer
    except Exception as exc:
        raise RuntimeError(f"Could not import Cluster AI/PyTorch: {exc}") from exc

    checkpoint_file = Path(args.checkpoint).expanduser()
    if not checkpoint_file.is_file():
        raise RuntimeError(
            f"Checkpoint not found: {checkpoint_file}. Train the model first; "
            "the CLI does not download or fabricate model weights."
        )
    torch.manual_seed(args.seed)
    device = torch.device("cuda" if torch.cuda.is_available() and not args.cpu else "cpu")
    checkpoint = torch.load(checkpoint_file, map_location="cpu", weights_only=True)
    tokenizer = ByteTokenizer.from_dict(checkpoint["tokenizer"])
    model = ClusterLanguageModel(**checkpoint["model_config"])
    model.load_state_dict(checkpoint["model_state_dict"], strict=True)
    model.to(device).eval()
    return torch, model, tokenizer, device, checkpoint


def chat(args: argparse.Namespace) -> int:
    try:
        torch, model, tokenizer, device, checkpoint = load_engine(args)
        if str(core_dir()) not in sys.path:
            sys.path.insert(0, str(core_dir()))
        from chat import generate_reply
    except Exception as exc:
        print(f"clusterai: {exc}", file=sys.stderr)
        return 2

    session_id = args.session or uuid.uuid4().hex[:10]
    title = "New conversation"
    messages: list[dict[str, str]] = []
    if args.session:
        try:
            saved = read_session(args.session)
            messages = saved["messages"]
            title = saved.get("title", title)
        except FileNotFoundError:
            print(f"Session '{args.session}' was not found.", file=sys.stderr)
            return 2
        except (ValueError, OSError, json.JSONDecodeError) as exc:
            print(f"Could not load session: {exc}", file=sys.stderr)
            return 2

    sft = checkpoint.get("sft")
    stage = sft.get("stage") if isinstance(sft, dict) else None
    print(f"\n  Cluster AI CLI {VERSION}")
    print(f"  Model session · {session_id}")
    print(f"  Device: {device} · checkpoint step: {checkpoint.get('step', 'unknown')}")
    print(f"  Stage: {stage or 'pretraining_or_unknown'}")
    if not stage:
        print("  Note: checkpoint is not marked assistant-SFT; output may be incoherent.")
    print("  Type /help for commands. Conversations save locally in ~/.clusterai/sessions.")
    if messages:
        print(f"  Resumed {len(messages)} messages.")
    try:
        while True:
            try:
                user_text = input("\n› ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nSession ended.")
                break
            if not user_text:
                continue
            if user_text.startswith("/"):
                command, _, argument = user_text.partition(" ")
                command = command.lower()
                if command in ("/exit", "/quit"):
                    break
                if command == "/help":
                    print("  /help             Show commands")
                    print("  /clear            Clear current conversation context")
                    print("  /save [title]     Save this conversation")
                    print("  /sessions         List saved conversations")
                    print("  /resume ID        Resume a saved conversation (start with --session ID)")
                    print("  /info             Show model/session information")
                    print("  /exit             Exit Cluster AI")
                elif command == "/clear":
                    messages = []
                    title = "New conversation"
                    print("Conversation context cleared.")
                elif command == "/save":
                    if argument.strip() and title == "New conversation":
                        title = argument.strip()[:80]
                    save_session(session_id, messages, title)
                    print(f"Saved: {session_path(session_id)}")
                elif command == "/sessions":
                    show_sessions()
                elif command == "/resume":
                    try:
                        saved = read_session(argument.strip())
                        messages = saved["messages"]
                        session_id = saved["id"]
                        title = saved.get("title", "Resumed conversation")
                        print(f"Resumed session {session_id}.")
                    except Exception as exc:
                        print(f"Unable to resume session: {exc}")
                elif command == "/info":
                    print(f"  Session: {session_id}")
                    print(f"  Messages: {len(messages)}")
                    print(f"  Checkpoint: {args.checkpoint}")
                    print(f"  Device: {device}")
                else:
                    print(f"Unknown command: {command}. Type /help.")
                continue

            if title == "New conversation":
                title = user_text[:80]
            messages.append({"role": "user", "content": user_text})
            try:
                with torch.inference_mode():
                    response = generate_reply(
                        model, tokenizer, messages, device,
                        max_new_tokens=args.max_new_tokens,
                        temperature=args.temperature,
                        top_k=args.top_k,
                    )
                print(f"\nCluster AI\n{response or '(empty response)'}")
                if response:
                    messages.append({"role": "assistant", "content": response})
                save_session(session_id, messages, title)
            except KeyboardInterrupt:
                print("\nGeneration interrupted.")
            except Exception as exc:
                print(f"Generation error: {exc}", file=sys.stderr)
                if messages and messages[-1]["role"] == "user":
                    messages.pop()
    finally:
        try:
            save_session(session_id, messages, title)
        except OSError:
            pass
    print(f"\nSession saved · {session_id}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="clusterai", description="Cluster AI terminal assistant")
    parser.add_argument("--version", action="version", version=f"Cluster AI CLI {VERSION}")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("doctor", help="check local model/runtime prerequisites")
    sub.add_parser("version", help="show CLI version")
    sub.add_parser("sessions", help="list saved chat sessions")
    dataset = sub.add_parser("dataset", help="inspect the official native Cluster AI dataset")
    dataset.add_argument("action", nargs="?", choices=("status", "preflight"), default="status")
    train = sub.add_parser("train", help="run the gated native-only CPU training pipeline")
    train.add_argument("--max-steps", type=int, help="override configured smoke-run steps")
    config = sub.add_parser("config", help="configure the local CLI")
    config.add_argument("key", nargs="?")
    config.add_argument("value", nargs="?")
    run = sub.add_parser("chat", help="start an interactive chat")
    run.add_argument("--checkpoint", default=str(checkpoint_path()))
    run.add_argument("--session", help="resume a saved session by ID")
    run.add_argument("--max-new-tokens", type=int, default=512)
    run.add_argument("--temperature", type=float, default=0.8)
    run.add_argument("--top-k", type=int, default=40)
    run.add_argument("--seed", type=int, default=42)
    run.add_argument("--cpu", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        argv = ["chat"]
    if argv[0] == "--doctor":
        argv[0] = "doctor"
    args = build_parser().parse_args(argv)
    if args.command == "doctor":
        return doctor()
    if args.command == "version":
        print(f"Cluster AI CLI {VERSION}")
        return 0
    if args.command == "sessions":
        show_sessions()
        return 0
    if args.command == "dataset":
        return run_dataset_check(preflight=args.action == "preflight")
    if args.command == "train":
        return train_native(args)
    if args.command == "config":
        config = load_config()
        if not args.key:
            print(json.dumps(config, indent=2) if config else "No configuration saved.")
            return 0
        if args.value is None:
            print(config.get(args.key, "(not set)"))
            return 0
        if args.key not in {"checkpoint"}:
            print("Supported config keys: checkpoint", file=sys.stderr)
            return 2
        config[args.key] = args.value
        save_config(config)
        print(f"Saved {args.key}.")
        return 0
    if args.command == "chat":
        if args.max_new_tokens < 1 or args.top_k < 1 or args.temperature <= 0:
            print("Invalid generation settings: token/top-k must be positive and temperature > 0.", file=sys.stderr)
            return 2
        return chat(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
