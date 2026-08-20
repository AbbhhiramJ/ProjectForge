# ProjectForge

A local-first autonomous project builder powered by Ollama.

## Flow

`Idea -> Planner -> SPEC.md -> Coder -> Validation -> Fixer -> Working MVP`

## Requirements

- Python 3.10+
- Ollama
- A coding model, for example:

```bash
ollama pull qwen2.5-coder:7b
```

## Install

```bash
git clone https://github.com/AbbhhiramJ/ProjectForge.git
cd ProjectForge
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Usage

```bash
projectforge "build a FastAPI expense tracker" --output ./expense-tracker
```

Optional model and retries:

```bash
projectforge "build a CLI password manager" \
  --model qwen2.5-coder:7b \
  --retries 3 \
  --output ./password-manager
```

The generated project receives `SPEC.md` and `BUILD.log` so failures can be inspected and fixed.

## Current MVP limits

- Validation currently uses Python compilation or `npm test` detection.
- Generated code quality depends on the local model.
- GitHub publishing of generated projects is the next automation layer.
