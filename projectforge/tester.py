import subprocess
from pathlib import Path

IGNORED = {"SPEC.md", "BUILD.log", ".gitignore", "README.md"}

def _project_files(project_dir: Path):
    return [p for p in project_dir.rglob("*") if p.is_file() and p.name not in IGNORED]

def run_checks(project_dir: Path) -> tuple[bool, str]:
    files = _project_files(project_dir)
    if not files:
        return False, "Validation failed: no generated project files were found."

    python_files = list(project_dir.rglob("*.py"))
    package_json = project_dir / "package.json"
    requirements = project_dir / "requirements.txt"

    if python_files:
        commands = [["python", "-m", "compileall", "."]]
    elif package_json.exists():
        commands = [["npm", "test", "--", "--runInBand"]]
    else:
        return False, "Validation failed: no supported source files or package manifest were generated."

    logs = []
    for cmd in commands:
        try:
            result = subprocess.run(cmd, cwd=project_dir, capture_output=True, text=True, timeout=300)
        except FileNotFoundError:
            return False, f"Validation command not found: {cmd[0]}"
        logs.append(f"$ {' '.join(cmd)}\n{result.stdout}\n{result.stderr}")
        if result.returncode != 0:
            return False, "\n".join(logs)

    if requirements.exists() and requirements.read_text().strip():
        logs.append("requirements.txt detected; dependency installation is required before runtime validation.")
    return True, "\n".join(logs)
