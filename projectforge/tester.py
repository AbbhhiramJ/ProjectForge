import subprocess
from pathlib import Path

def run_checks(project_dir: Path) -> tuple[bool, str]:
    commands = []
    if (project_dir / "package.json").exists():
        commands.append(["npm", "test", "--", "--runInBand"])
    elif (project_dir / "pyproject.toml").exists() or list(project_dir.rglob("*.py")):
        commands.append(["python", "-m", "compileall", "."])
    else:
        return True, "No supported test command detected."
    logs = []
    for cmd in commands:
        result = subprocess.run(cmd, cwd=project_dir, capture_output=True, text=True, timeout=300)
        logs.append(f"$ {' '.join(cmd)}\n{result.stdout}\n{result.stderr}")
        if result.returncode != 0:
            return False, "\n".join(logs)
    return True, "\n".join(logs)
