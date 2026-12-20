# Contributing

Thanks for helping improve Cluster AI CLI.

## Scope

This repository contains the terminal client and Termux packaging work. The language model, tokenizer, training pipeline, and dataset belong in [NodescaleAi/Cluster-ai](https://github.com/NodescaleAi/Cluster-ai).

## Local checks

```sh
python -m py_compile clusterai_cli.py
python -m unittest discover -s tests -v
```

## Pull requests

- Keep changes focused and explain the user-visible behavior.
- Add or update tests for changed behavior.
- Do not commit model checkpoints, private conversations, API keys, or personal data.
- Do not claim that a model is trained, multilingual, or capable without reproducible evaluation.
- Do not add third-party training data to this CLI repository.
- Do not claim `pkg install clusterai` works until an actual package is published and tested.

## Termux compatibility

Test on a clean Termux installation where possible. Record Android version, device architecture, Termux package versions, Python version, and PyTorch availability when reporting runtime problems.
