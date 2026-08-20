import json
import re
from pathlib import Path
from .ollama import generate

BLOCK = re.compile(r"```(?:file:)?([^\n`]+)\n(.*?)```", re.S)

def write_project(spec: str, output: Path, model: str) -> list[str]:
    prompt = f'''You are implementing a software project. Based on the specification below, return ONLY file blocks in this exact format:\n```path/to/file\nfile content\n```\nDo not include prose. Build a minimal working MVP.\n\nSPEC:\n{spec}'''
    response = generate(prompt, model)
    written = []
    for path, content in BLOCK.findall(response):
        path = path.strip().replace("file:", "").strip()
        if path.startswith("/") or ".." in Path(path).parts:
            continue
        target = output / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content.rstrip() + "\n")
        written.append(path)
    return written
