import re
from pathlib import Path
from .ollama import generate

BLOCK = re.compile(r"```(?:file:)?([^\n`]+)\n(.*?)```", re.S)
PLACEHOLDER_PATHS = {"path/to/file", "path/to/filename", "path/to/your/file"}

def _valid_path(path: str) -> bool:
    candidate = Path(path)
    return bool(path) and not candidate.is_absolute() and ".." not in candidate.parts and path.lower() not in PLACEHOLDER_PATHS

def _parse_files(response: str):
    files = []
    for path, content in BLOCK.findall(response):
        path = path.strip().removeprefix("file:").strip()
        if _valid_path(path) and content.strip():
            files.append((path, content.rstrip() + "\n"))
    return files

def write_project(spec: str, output: Path, model: str) -> list[str]:
    prompt = f'''You are implementing a software project. Return ONLY real project files. Each code block MUST start with the actual relative file path on the first line, for example:\n```\napp/main.py\nfrom fastapi import FastAPI\napp = FastAPI()\n```\nNever use placeholders such as path/to/file. Create every file required for a minimal runnable MVP.\n\nSPEC:\n{spec}'''
    response = generate(prompt, model)
    files = _parse_files(response)
    if not files:
        raise RuntimeError("The model returned no valid project files. Try again or use a stronger model.")
    written = []
    for path, content in files:
        target = output / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)
        written.append(path)
    return written
