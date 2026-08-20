from pathlib import Path
from .coder import _parse_files
from .ollama import generate

def fix(spec: str, logs: str, project_dir: Path, model: str) -> list[str]:
    prompt = f'''A generated project failed validation. Return ONLY corrected or new files. Each code block must begin with a real relative file path, never path/to/file.\n\nSPEC:\n{spec}\n\nFAILURE LOG:\n{logs[-12000:]}'''
    response = generate(prompt, model)
    files = _parse_files(response)
    if not files:
        raise RuntimeError("The fixer returned no valid files.")
    written = []
    for path, content in files:
        target = project_dir / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)
        written.append(path)
    return written
