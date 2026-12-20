# Termux package release status

Target command:

```sh
pkg install clusterai
clusterai
```

**Not released yet.** This repository does not currently publish an APT repository, and creating a GitHub repository does not register a package with Termux.

Before publishing:

1. Pin the exact Cluster AI core source revision; do not build from a moving `main` branch.
2. Produce and verify a SHA-256 checksum for the source archive.
3. Define the package recipe and install the CLI entrypoint plus core Python files into Termux's package prefix.
4. Resolve the PyTorch dependency for supported Android/aarch64 Termux environments. A CLI wrapper alone cannot run inference.
5. Build on supported Termux package infrastructure, run package lint/tests, and install on a clean Android device.
6. Verify `clusterai --doctor` and a real checkpoint-backed inference session.
7. Submit the recipe to the appropriate Termux package repository and wait for review/publication.

Do not tell users `pkg install clusterai` works until the package is actually available from their configured Termux repositories.

## Local development install

Use the root README's development installer. It installs the CLI wrapper only; it does not install PyTorch, model weights, or the core project.
