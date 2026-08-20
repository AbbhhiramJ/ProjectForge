from pathlib import Path
from .coder import _parse_files
from .ollama import generate

def fix(spec: str, logs: str, project_dir: Path, model: str) -> list[str]:
    prompt = f'''A generated project failed validation. Return ONLY valid JSON with this exact shape: {{"files":[{{"path":"relative/path.ext","content":"full file content"}}]}}. Include corrected or new files only. Never use markdown or placeholders.\n\nSPEC:\n{spec}\n\nFAILURE LOG:\n{logs[-12000:]}'''
    response = generate(prompt, model)
    files = _parse_files(response)
    if not files:
        response = generate(prompt + "\nYour previous response was invalid. Return JSON only.", model)
        files = _parse_files(response)
    if not files:
        raise RuntimeError("The fixer returned no valid files after two attempts.")
    written = []
    for path, content in files:
        target = project_dir / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)
        written.append(path)
    return written
