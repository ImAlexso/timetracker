from __future__ import annotations

import argparse
import datetime as dt
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPORT_DIR = PROJECT_ROOT / "tools" / "context_exports"

EXCLUDED_DIRS = {
    ".git",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    "context_exports",
}

EXCLUDED_SUFFIXES = {
    ".pyc",
    ".pyo",
    ".pyd",
}

EXCLUDED_FILES = {
    ".env",
}

DEFAULT_EXPLICIT_FILES = [
    "run.py",
    "config.py",
    "requirements.txt",
    "docker-compose.yml",
    "Dockerfile",
    ".gitignore",
    ".dockerignore",
]

DEFAULT_GLOBS = [
    "app/**/*.py",
    "app/templates/**/*.html",
    "docs/**/*.md",
    "scripts/**/*.py",
    "tests/**/*.py",
    "migrations/env.py",
    "migrations/versions/*.py",
]


def is_excluded(path: Path) -> bool:
    rel_parts = path.relative_to(PROJECT_ROOT).parts

    if any(part in EXCLUDED_DIRS for part in rel_parts):
        return True

    if path.name in EXCLUDED_FILES:
        return True

    if path.suffix in EXCLUDED_SUFFIXES:
        return True

    if path.name.endswith(".bak"):
        return True

    return False


def language_for(path: Path) -> str:
    if path.suffix == ".py":
        return "python"
    if path.suffix == ".html":
        return "html"
    if path.suffix in {".yml", ".yaml"}:
        return "yaml"
    if path.suffix == ".md":
        return "markdown"
    if path.name == "Dockerfile":
        return "dockerfile"
    if path.suffix == ".txt":
        return "text"
    return "text"


def read_file(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8", errors="replace")


def run_command(command: list[str]) -> str:
    try:
        result = subprocess.run(
            command,
            cwd=PROJECT_ROOT,
            text=True,
            capture_output=True,
            check=False,
        )

        output = result.stdout.strip()

        if result.stderr.strip():
            output += "\n\nSTDERR:\n" + result.stderr.strip()

        return output.strip() or "(sin salida)"
    except Exception as exc:
        return f"No se pudo ejecutar {' '.join(command)}: {exc}"


def collect_files(extra_paths: list[str]) -> list[Path]:
    files: set[Path] = set()

    for relative in DEFAULT_EXPLICIT_FILES:
        path = PROJECT_ROOT / relative
        if path.exists() and path.is_file() and not is_excluded(path):
            files.add(path)

    for pattern in DEFAULT_GLOBS:
        for path in PROJECT_ROOT.glob(pattern):
            if path.exists() and path.is_file() and not is_excluded(path):
                files.add(path)

    for relative in extra_paths:
        path = PROJECT_ROOT / relative

        if not path.exists():
            print(f"[WARN] No existe: {relative}", file=sys.stderr)
            continue

        if path.is_file() and not is_excluded(path):
            files.add(path)

        if path.is_dir():
            for child in path.rglob("*"):
                if child.is_file() and not is_excluded(child):
                    files.add(child)

    return sorted(files, key=lambda p: str(p.relative_to(PROJECT_ROOT)))


def build_tree() -> str:
    lines: list[str] = ["."]

    def walk(directory: Path, prefix: str = "") -> None:
        children = [
            child for child in sorted(directory.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
            if not is_excluded(child)
        ]

        for index, child in enumerate(children):
            connector = "└── " if index == len(children) - 1 else "├── "
            lines.append(prefix + connector + child.name)

            if child.is_dir():
                extension = "    " if index == len(children) - 1 else "│   "
                walk(child, prefix + extension)

    walk(PROJECT_ROOT)

    return "\n".join(lines)


def build_flask_routes() -> str:
    try:
        sys.path.insert(0, str(PROJECT_ROOT))

        from app import create_app  # noqa: WPS433

        app = create_app()

        rows = []
        for rule in sorted(app.url_map.iter_rules(), key=lambda r: str(r)):
            methods = ",".join(sorted(rule.methods - {"HEAD", "OPTIONS"}))
            rows.append(f"{methods:10} {rule.rule:35} -> {rule.endpoint}")

        return "\n".join(rows) or "(sin rutas)"
    except Exception as exc:
        return f"No se pudo generar el mapa de rutas Flask: {exc}"


def write_snapshot(files: list[Path]) -> Path:
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = EXPORT_DIR / f"context_{timestamp}.md"

    sections: list[str] = []

    sections.append("# TimeTracker - Context Snapshot")
    sections.append("")
    sections.append(f"- Generated at: `{timestamp}`")
    sections.append(f"- Project root: `{PROJECT_ROOT}`")
    sections.append("")

    sections.append("## Git status")
    sections.append("")
    sections.append("```text")
    sections.append(run_command(["git", "status", "--short"]))
    sections.append("```")
    sections.append("")

    sections.append("## Last commits")
    sections.append("")
    sections.append("```text")
    sections.append(run_command(["git", "log", "--oneline", "--max-count=8"]))
    sections.append("```")
    sections.append("")

    sections.append("## Project tree")
    sections.append("")
    sections.append("```text")
    sections.append(build_tree())
    sections.append("```")
    sections.append("")

    sections.append("## Flask route map")
    sections.append("")
    sections.append("```text")
    sections.append(build_flask_routes())
    sections.append("```")
    sections.append("")

    sections.append("## Files included")
    sections.append("")
    for path in files:
        sections.append(f"- `{path.relative_to(PROJECT_ROOT)}`")
    sections.append("")

    sections.append("## File contents")
    sections.append("")

    for path in files:
        relative = path.relative_to(PROJECT_ROOT)
        content = read_file(path)
        lang = language_for(path)

        sections.append(f"### `{relative}`")
        sections.append("")
        sections.append(f"```{lang}")
        sections.append(content.rstrip())
        sections.append("```")
        sections.append("")

    output_path.write_text("\n".join(sections), encoding="utf-8")

    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Exporta un snapshot Markdown del código relevante del proyecto."
    )
    parser.add_argument(
        "paths",
        nargs="*",
        help="Rutas extra a incluir, por ejemplo app/routes app/templates/entries",
    )

    args = parser.parse_args()

    files = collect_files(args.paths)
    output_path = write_snapshot(files)

    print(f"Snapshot generado: {output_path}")


if __name__ == "__main__":
    main()
