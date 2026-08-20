import json
import re
from pathlib import Path
from .ollama import generate

BLOCK = re.compile(r"```(?:file:)?([^\n`]+)\n(.*?)```", re.S)
PLACEHOLDER_PATHS = {"path/to/file", "path/to/filename", "path/to/your/file"}

def _valid_path(path: str) -> bool:
    candidate = Path(path)
    return bool(path) and not candidate.is_absolute() and ".." not in candidate.parts and path.lower() not in PLACEHOLDER_PATHS

def _normalize_files(data):
    if not isinstance(data, dict) or not isinstance(data.get("files"), list):
        return []
    files = []
    for item in data["files"]:
        if not isinstance(item, dict):
            continue
        path, content = item.get("path"), item.get("content")
        if isinstance(path, str) and isinstance(content, str):
            path = path.strip()
            if _valid_path(path) and content.strip():
                files.append((path, content.rstrip() + "\n"))
    return files

def _parse_files(response: str):
    text = response.strip()
    candidates = [text]
    if text.startswith("```") and text.endswith("```"):
        candidates.append(text.split("\n", 1)[-1].rsplit("```", 1)[0].strip())
    for candidate in candidates:
        try:
            files = _normalize_files(json.loads(candidate))
            if files:
                return files
        except json.JSONDecodeError:
            pass
    files = []
    for path, content in BLOCK.findall(response):
        path = path.strip().removeprefix("file:").strip()
        if _valid_path(path) and content.strip():
            files.append((path, content.rstrip() + "\n"))
    return files

def _prompt(spec: str) -> str:
    return f'''You are implementing a software project. Return ONLY valid JSON, with no markdown and no explanation. Use exactly this shape:\n{{"files":[{{"path":"requirements.txt","content":"fastapi\\nuvicorn\\n"}},{{"path":"app/main.py","content":"from fastapi import FastAPI\\n\\napp = FastAPI()\\n"}}]}}\nEvery path must be a real relative project path. Never use placeholders such as path/to/file. Include all files required for a minimal runnable MVP.\n\nSPEC:\n{spec}'''

def write_project(spec: str, output: Path, model: str) -> list[str]:
    response = generate(_prompt(spec), model)
    files = _parse_files(response)
    if not files:
        retry = generate(_prompt(spec) + "\nYour previous response was invalid. Return the JSON object only.", model)
        files = _parse_files(retry)
    if not files:
        raise RuntimeError("The model returned no valid project files after two attempts.")
    written = []
    for path, content in files:
        target = output / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)
        written.append(path)
    return written
