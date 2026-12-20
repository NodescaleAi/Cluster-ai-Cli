# Cluster AI CLI

A dedicated Termux command-line interface for the original [Cluster AI](https://github.com/NodescaleAi/Cluster-ai) model project.

## Current status

This repository starts the CLI implementation. It is **not yet published in a Termux APT repository**, so `pkg install clusterai` will not work until the package is built, tested on-device, and accepted/published through a Termux package repository.

The CLI is intentionally a thin client for the real Cluster AI source. It does not pretend to be a model, download fake weights, or return hardcoded answers.

## Development install (Termux)

Install the basic tools:

```sh
pkg update
pkg install git python
git clone https://github.com/NodescaleAi/Cluster-ai-Cli.git
cd Cluster-ai-Cli
mkdir -p "$HOME/.local/bin"
cp clusterai_cli.py "$HOME/.local/bin/clusterai"
chmod +x "$HOME/.local/bin/clusterai"
```

Ensure `$HOME/.local/bin` is on PATH, then set the location of the Cluster AI source:

```sh
export CLUSTERAI_CORE_DIR="$HOME/Cluster-ai"
clusterai
```

Clone the core repository first if needed:

```sh
git clone https://github.com/NodescaleAi/Cluster-ai.git "$HOME/Cluster-ai"
```

For persistence, add the export line to `~/.bashrc`.

## Commands

- `clusterai` — open interactive chat
- `clusterai chat` — open interactive chat
- `clusterai doctor` — check CLI, source tree, Python, PyTorch, and checkpoint
- `clusterai version` — print CLI version
- `clusterai --help` — show help

Chat options are forwarded to the core chat runner, for example:

```sh
clusterai chat --checkpoint "$HOME/.clusterai/cluster_ai.pt" --temperature 0.7
```

## Model requirements

The current core chat runner uses PyTorch and a trained Cluster AI checkpoint. The CLI itself uses only Python's standard library, but model inference cannot run until a compatible PyTorch runtime and checkpoint are available.

Default checkpoint: `~/.clusterai/cluster_ai.pt`

Override it with `CLUSTERAI_CHECKPOINT` or `--checkpoint`.

## Requested package command

The target user experience is:

```sh
pkg install clusterai
clusterai
```

That exact package command is a release goal, not a currently available install method. See [Termux packaging status](packaging/termux/README.md) before treating it as released.

## Safety and integrity

- No credentials or API keys are required by this CLI.
- No checkpoint is silently downloaded.
- The CLI does not claim that the model is trained or capable when a checkpoint is missing.
- Package releases must use a pinned core revision and verified source checksum.
