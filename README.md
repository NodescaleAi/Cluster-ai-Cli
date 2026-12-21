# Cluster AI CLI

A standalone, open-source terminal client for the original [NodeScaleAI Cluster AI](https://github.com/NodescaleAi/Cluster-ai) model. It is designed for Termux on Android first, with a Codex-inspired command-line workflow: one command to launch, slash commands inside chat, persistent local sessions, diagnostics, and configuration.

This is an independent implementation. It does not copy Codex source or claim feature parity with Codex.

## Status

**Development release: 0.3.0.** The interactive client and local session manager are implemented. Termux APT packaging and publication are not complete, so `pkg install clusterai` is a target install command, not yet a working repository install.

## Development install (Termux)

Install prerequisites:

```sh
pkg update
pkg install git python -y
git clone https://github.com/NodescaleAi/Cluster-ai.git "$HOME/Cluster-ai"
git clone https://github.com/NodescaleAi/Cluster-ai-Cli.git
cd Cluster-ai-Cli
bash install.sh
```

Add the command directory to PATH if the installer asks:

```sh
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

Point the CLI at the core repository:

```sh
echo 'export CLUSTERAI_CORE_DIR="$HOME/Cluster-ai"' >> ~/.bashrc
source ~/.bashrc
```

Launch:

```sh
clusterai
```

The installer creates a user-local launcher; it does not require root access.

## Interactive commands

Inside a chat:

| Command | Action |
|---|---|
| `/help` | Show available commands |
| `/clear` | Clear current context |
| `/save [title]` | Save the current conversation |
| `/sessions` | List saved sessions |
| `/resume ID` | Load a saved session into the current terminal |
| `/info` | Show model and session details |
| `/exit` | Exit and save |

Outside chat:

```sh
clusterai
clusterai chat --cpu
clusterai chat --session SESSION_ID
clusterai doctor
clusterai dataset status
clusterai dataset preflight
clusterai train --max-steps 100
clusterai sessions
clusterai config
clusterai config checkpoint "$HOME/.clusterai/cluster_ai.pt"
clusterai --version
clusterai --help
```

Sessions and configuration are stored locally under `~/.clusterai/`. No chat history is uploaded by this CLI.

## Official native dataset and training

The CLI reads the official native dataset directly from the core repository at `data/native/cluster_native_v1.jsonl`; it does not maintain a second copy. Use `clusterai dataset status` to audit it and `clusterai dataset preflight` to check readiness. `clusterai train` runs the core native-only CPU pipeline, which verifies human-review evidence and rights status before preparing data or training. If a gate is pending, training stops without changing approvals.

The current seed dataset is small. A successful run would be a pipeline smoke experiment, not a capable assistant model.

## Model integration

The CLI loads the actual Cluster AI model implementation from `CLUSTERAI_CORE_DIR` and calls its generation function. It does not contain a canned response dictionary or pretend to train the model.

The core currently uses PyTorch and a compatible trained checkpoint. Set a checkpoint with:

```sh
clusterai config checkpoint /absolute/path/to/cluster_ai.pt
```

Or set `CLUSTERAI_CHECKPOINT`. A missing checkpoint or unsupported PyTorch build will produce an explicit error. The CLI does not silently download weights.

## Requested package install

The desired end-user experience is:

```sh
pkg install clusterai
clusterai
```

This requires a Termux package recipe, a tested Android-compatible dependency plan, package review, and publication in a configured APT repository. Until that release exists, use the development install above. A GitHub repository by itself does not make a package available through `pkg`.

## Development and tests

```sh
python -m py_compile clusterai_cli.py
python -m unittest discover -s tests -v
```

CI runs the same smoke tests on pushes and pull requests.

## Roadmap

- [x] Termux user-local installer
- [x] Interactive chat launcher using the real Cluster AI generation code
- [x] Slash-command interface
- [x] Local conversation persistence and resume
- [x] Runtime diagnostics and local config
- [x] Official native dataset status/preflight and gated training commands
- [x] Automated smoke-test workflow
- [ ] Better terminal rendering and streaming token output
- [ ] Model download/import manager with checksum verification
- [ ] Android/Termux PyTorch compatibility matrix
- [ ] Termux package recipe and reproducible package build
- [ ] Publish `clusterai` in a Termux APT repository
