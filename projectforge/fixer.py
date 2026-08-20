from pathlib import Path
from .coder import write_project
from .ollama import generate

def fix(spec: str, logs: str, project_dir: Path, model: str) -> list[str]:
    prompt = f'''A generated project failed validation. Return ONLY corrected or new files using blocks: ```path\ncontent\n```. Do not explain.\n\nSPEC:\n{spec}\n\nFAILURE LOG:\n{logs[-12000:]}'''
    response = generate(prompt, model)
    # Reuse parser by temporarily treating response as a specification is not appropriate;
    # write blocks directly here.
    import re
    pattern = re.compile(r"```(?:file:)?([^\n`]+)\n(.*?)```", re.S)
    written = []
    for path, content in pattern.findall(response):
        path = path.strip().replace("file:", "").strip()
        if path.startswith("/") or ".." in Path(path).parts:
            continue
        target = project_dir / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content.rstrip() + "\n")
        written.append(path)
    return written
