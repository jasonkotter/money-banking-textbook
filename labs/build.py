"""Build the in-class Colab labs from their sources, and optionally test them against live data.

Each lab is written as a plain Python file in src/, in "percent" format: a line `# %%` starts
a code cell and `# %% [markdown]` starts a text cell, whose lines begin with `# `. That keeps
the labs easy to edit and to diff. This script turns each source into a notebook (.ipynb) in
this folder, with no outputs, ready to open in Colab.

    python site/labs/build.py            # build every notebook
    python site/labs/build.py --test     # build, then run every notebook top to bottom, live

--test needs nbclient (it is in the mb-book environment). It runs each notebook in a scratch
folder, so the files a lab saves (charts, CSVs) do not land in the repo, and it stands in for
Colab's Secrets panel by reading FRED_API_KEY from the environment. It prints each cell's
text output and stops on the first error.
"""
import base64
import json
import os
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"


def cells_from_source(text):
    """Split a percent-format source into (kind, lines) cells."""
    cells, kind, lines = [], None, []
    for line in text.splitlines():
        m = re.match(r"^# %%( \[markdown\])?\s*$", line)
        if m:
            if kind:
                cells.append((kind, lines))
            kind, lines = ("markdown" if m.group(1) else "code"), []
        elif kind:
            lines.append(line)
    if kind:
        cells.append((kind, lines))
    out = []
    for kind, lines in cells:
        while lines and not lines[-1].strip():
            lines.pop()
        while lines and not lines[0].strip():
            lines.pop(0)
        if kind == "markdown":
            lines = [re.sub(r"^# ?", "", l) if l.startswith("#") else l for l in lines]
        out.append((kind, "\n".join(lines)))
    return out


def notebook(cells, title):
    nb_cells = []
    for i, (kind, text) in enumerate(cells, 1):
        source = [l + "\n" for l in text.split("\n")]
        source[-1] = source[-1].rstrip("\n")
        cell = {"cell_type": kind, "id": f"cell-{i:02d}", "metadata": {}, "source": source}
        if kind == "code":
            cell.update(execution_count=None, outputs=[])
        nb_cells.append(cell)
    return {
        "cells": nb_cells,
        "metadata": {
            "colab": {"provenance": [], "toc_visible": True, "name": title},
            "kernelspec": {"display_name": "Python 3", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def build():
    built = []
    for src in sorted(SRC.glob("lab*.py")):
        dest = HERE / (src.stem + ".ipynb")
        nb = notebook(cells_from_source(src.read_text(encoding="utf-8")), dest.name)
        dest.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        built.append(dest)
        print(f"built {dest.relative_to(HERE.parent)} ({len(nb['cells'])} cells)")
    return built


# Stand-in for google.colab.userdata, used only by --test: reads FRED_API_KEY from the
# environment (or, on Windows, the user's saved environment settings) instead of Colab Secrets.
STUB = '''
import os, sys
def get(name):
    value = os.environ.get(name)
    if not value and sys.platform == "win32":
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
            value = winreg.QueryValueEx(h, name)[0]
    return value
'''


def test(paths):
    import nbformat
    from nbclient import NotebookClient

    scratch = Path(tempfile.mkdtemp(prefix="mb-labs-"))
    pkg = scratch / "stub" / "google" / "colab"
    pkg.mkdir(parents=True)
    (pkg.parent / "__init__.py").write_text("")
    (pkg / "__init__.py").write_text("")
    (pkg / "userdata.py").write_text(STUB)
    os.environ["PYTHONPATH"] = str(scratch / "stub") + os.pathsep + os.environ.get("PYTHONPATH", "")
    # A conda kernel started outside an activated env dies on import unless the env's DLL
    # folders are on PATH (site/tools/quarto.ps1 does the same for the book).
    env = Path(sys.prefix)
    os.environ["PATH"] = os.pathsep.join(
        [str(env), str(env / "Scripts"), str(env / "Library" / "bin"), os.environ.get("PATH", "")])

    for path in paths:
        print(f"\n=== {path.name}")
        nb = nbformat.read(path, as_version=4)
        run_dir = scratch / path.stem
        run_dir.mkdir()
        NotebookClient(nb, timeout=180, kernel_name="python3",
                       resources={"metadata": {"path": str(run_dir)}}).execute()
        for cell in nb.cells:
            if cell.cell_type != "code":
                continue
            for out in cell.outputs:
                text = out.get("text") or out.get("data", {}).get("text/plain")
                if text and "<Figure" not in text and "<Axes" not in text:
                    print(f"[{cell.id}] {text.rstrip()}")
        files = sorted(p.name for p in run_dir.iterdir())
        images = [o["data"]["image/png"] for c in nb.cells if c.cell_type == "code"
                  for o in c.outputs if "image/png" in o.get("data", {})]
        for i, png in enumerate(images, 1):     # save each inline chart, to look at
            (run_dir / f"_inline_{i}.png").write_bytes(base64.b64decode(png))
        print(f"--- ok: {len(images)} charts drawn; files the lab wrote: {files or 'none'}")
    print(f"\nScratch folder: {scratch}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    paths = build()
    if "--test" in sys.argv:
        only = [a for a in sys.argv[1:] if not a.startswith("--")]
        test([p for p in paths if not only or any(o in p.name for o in only)])
