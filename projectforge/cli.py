import argparse
from pathlib import Path
from .planner import plan
from .coder import write_project
from .tester import run_checks
from .fixer import fix


def main():
    parser = argparse.ArgumentParser(description="Build projects locally with Ollama")
    parser.add_argument("idea", nargs="+", help="Project idea")
    parser.add_argument("--output", default="./build", help="Output directory")
    parser.add_argument("--model", default="qwen2.5-coder:7b")
    parser.add_argument("--retries", type=int, default=2)
    args = parser.parse_args()

    idea = " ".join(args.idea)
    output = Path(args.output).resolve()
    output.mkdir(parents=True, exist_ok=True)

    try:
        print("[1/4] Planning...")
        spec = plan(idea, args.model)
        (output / "SPEC.md").write_text(spec)

        print("[2/4] Generating project...")
        written = write_project(spec, output, args.model)
        print(f"Wrote {len(written)} files")

        for attempt in range(args.retries + 1):
            print(f"[3/4] Validating attempt {attempt + 1}...")
            ok, logs = run_checks(output)
            (output / "BUILD.log").write_text(logs)
            if ok:
                print("[4/4] Build validated.")
                return
            if attempt == args.retries:
                raise RuntimeError("Build failed after maximum retries. See BUILD.log")
            print("Fixing failures...")
            fixed = fix(spec, logs, output, args.model)
            print(f"Updated {len(fixed)} files")
    except Exception as exc:
        raise SystemExit(f"ProjectForge failed: {exc}")

if __name__ == "__main__":
    main()
