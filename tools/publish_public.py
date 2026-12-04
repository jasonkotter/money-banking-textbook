"""Publish the book and the Colab labs to the public GitHub repository.

The course repository stays private and has no remote. This script copies a clean set of
files from site/ into a separate checkout of the public repository and pushes it:

    site/<sources>   -> public repo root (chapters, labs, styles, scripts; no data, no README)
    site/_book/      -> public repo docs/  (GitHub Pages serves main /docs)
    tools/public_README.md -> README.md
    site/.github/          -> .github/ (the Pages workflow, which refreshes the dashboard daily)

Public repository: https://github.com/jasonkotter/money-banking-textbook
Local checkout:     <course repo>/public-textbook/  (git-ignored by the course repo)

The public repository deploys docs/ with its own Action (Settings > Pages > Source: GitHub
Actions), re-rendering only the Economy Dashboard from live FRED data on every push and every
morning. The chapters stay as rendered here.

Render the book first (tools/quarto.ps1 render site). Then, from the course repo root:

    python site/tools/publish_public.py "Update Ch. 5"      # copy, commit, push
    python site/tools/publish_public.py --dry-run           # copy and show changes, no commit

Before committing it refuses to go on if any copied file contains the FRED API key, a local
Windows user path, or a path from the private folders (Grades, Exams, transcripts, ...).
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
TARGET = ROOT / "public-textbook"
REMOTE = "https://github.com/jasonkotter/money-banking-textbook.git"

# What goes public from site/. Everything else (data/, _book/ as such, .quarto/, README.md) stays.
INCLUDE = ["_quarto.yml", "index.qmd", "dashboard.qmd", "_tokens.scss", "styles.scss",
           "mb_theme.py", "environment.yml", "assets", "chapters", "dashboard", "labs",
           "data_scripts", "tools", ".github"]
SKIP = shutil.ignore_patterns("__pycache__", "*.pyc", "*.quarto_ipynb*", ".ipynb_checkpoints",
                              "public_README.md", "_inline_*.png")
PRIVATE_PATHS = re.compile(r"(^|/)(Grades|Exams|Quizzes|Homework|Lectures|Voice|Project Grades)(/|$)"
                           r"|_raw\.md$|transcript", re.I)
GITIGNORE = "__pycache__/\n*.pyc\n.quarto/\n_book/\n*.quarto_ipynb\ndata/\n"


def git(*args, check=True):
    return subprocess.run(["git", "-C", str(TARGET), *args], check=check,
                          capture_output=True, text=True, encoding="utf-8")


def fred_key():
    key = os.environ.get("FRED_API_KEY")
    if not key and sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
                key = winreg.QueryValueEx(k, "FRED_API_KEY")[0]
        except OSError:
            key = None
    return key


def sync():
    if not (TARGET / ".git").exists():
        sys.exit(f"No checkout at {TARGET}. Clone it first:\n  git clone {REMOTE} {TARGET}")
    if not (SITE / "_book" / "index.html").exists():
        sys.exit("site/_book is missing: render the book first (tools/quarto.ps1 render site).")
    for item in TARGET.iterdir():          # start clean, so deleted files disappear too
        if item.name == ".git":
            continue
        shutil.rmtree(item) if item.is_dir() else item.unlink()
    for name in INCLUDE:
        src = SITE / name
        if src.is_dir():
            shutil.copytree(src, TARGET / name, ignore=SKIP)
        elif src.exists():
            shutil.copy2(src, TARGET / name)
    shutil.copytree(SITE / "_book", TARGET / "docs", ignore=SKIP)
    (TARGET / "docs" / ".nojekyll").write_text("")
    shutil.copy2(SITE / "tools" / "public_README.md", TARGET / "README.md")
    (TARGET / ".gitignore").write_text(GITIGNORE)


def scan():
    key = fred_key()
    problems = []
    for path in TARGET.rglob("*"):
        if ".git" in path.parts or not path.is_file():
            continue
        rel = path.relative_to(TARGET).as_posix()
        if PRIVATE_PATHS.search(rel):
            problems.append(f"{rel}: private-looking path")
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".woff", ".woff2", ".ttf", ".ico"}:
            continue
        text = path.read_bytes().decode("utf-8", errors="ignore")
        if key and key in text:
            problems.append(f"{rel}: contains the FRED API key")
        if re.search(r"C:[\\/]+Users[\\/]", text, flags=re.I):
            problems.append(f"{rel}: contains a local Windows user path")
    if problems:
        sys.exit("Not published:\n  " + "\n  ".join(problems))


def main():
    dry = "--dry-run" in sys.argv
    words = [a for a in sys.argv[1:] if a != "--dry-run"]
    message = words[0] if words else "Update the book"
    sync()
    scan()
    git("add", "-A")
    status = git("status", "--short").stdout
    changed = [line for line in status.splitlines() if line.strip()]
    print(f"{len(changed)} files changed")
    for line in changed[:40]:
        print("  " + line)
    if dry or not changed:
        if dry:
            git("reset", "-q")
        return
    git("commit", "-q", "-m", message)
    push = git("push", "-u", "origin", "main", check=False)
    if push.returncode:
        sys.exit("Push failed:\n" + push.stderr)
    print("Pushed:", git("log", "-1", "--format=%h %s").stdout.strip())


if __name__ == "__main__":
    main()
