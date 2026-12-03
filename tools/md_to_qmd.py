"""Convert textbook chapter drafts (.md) into online-book pages (.qmd).

Usage (from the repo root, any Python 3.10+):
    python site/tools/md_to_qmd.py ch05-banks-create-money [ch06-... ...]
    python site/tools/md_to_qmd.py --all          # every draft listed in _quarto.yml
    add --placeholders to preview a chapter whose snippets are not all written yet
    add --original to build from the first-edition drafts instead of the revised copies

Reads   textbook/chapters/revised/<key>_draft.md   (textbook/chapters/<key>_draft.md with --original;
        Appendix D's original lives in textbook/appendix-faith/)
Uses    site/chapters/_figures/_shared/   (_setup.md: shared by every chapter)
        site/labs/src/                    (lab titles, for the Open in Colab buttons)
        site/chapters/_figures/chNN/      (figure snippets, formulas.json, optional _setup.md;
                                       appendices use _figures/appA/, _figures/appB/)
Writes  site/chapters/<key>.qmd

Prose is carried over unchanged. Only markup changes: the metadata and editorial back
matter are dropped, formulas become LaTeX, and figures and tables are numbered in order
of appearance. Each figure callout is replaced by the snippet named after its ID
(":" -> "_"). A table callout with no snippet keeps the Markdown table that follows it
in the draft and gets a caption from the figure list (title + draft caption). In the
prose, "@fig:<id>" and "@tbl:<id>" become "Figure 5.3" and "Table 5.1" (an ID placed in
another chapter is numbered from that chapter's draft); in snippets, "@@N@@" becomes the
figure's own number, "@@N:<id>@@" another figure's number, and "@@DATA@@" the path to data/fred.
A draft line that starts with "<!-- needs:appD -->" is left out until an appD draft exists (any appendix letter works).
"""
import json
import re
import shutil
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
DRAFTS = SITE.parent / "textbook" / "chapters" / "revised"   # --original: textbook/chapters
SHARED = SITE / "chapters" / "_figures" / "_shared"
DATA_REL = "../data/fred"   # chunks run with site/chapters/ as the working directory
# Open in Colab buttons for the in-class labs (site/labs/, task A.4). Colab opens a notebook
# straight from a public GitHub repository: COLAB_LABS is the labs folder in the public book
# repository, which tools/publish_public.py fills. Set it to None to drop every button.
COLAB_LABS = "https://github.com/jasonkotter/money-banking-textbook/blob/main/labs"
LABS_SRC = SITE / "labs" / "src"
LABS = {   # chapter → its labs, in the order the buttons appear
    "ch01": ["lab00-colab-warmup"],
    "ch02": ["lab01-pulling-fred-data", "lab02-inflation-and-growth-rates"],
    "ch03": ["lab02-inflation-and-growth-rates"],
    "ch05": ["lab03-bank-balance-sheets"],
    "ch07": ["lab04-bankfind-and-fred-apis"],
    "ch11": ["lab05-fed-balance-sheet"],
}

DROP = {"chapter metadata", "suggested figures, charts, and tables", "source notes",
        "change log", "remaining editorial questions", "process notes"}
# Standard headings, written the same way in every chapter.
CANON = {"formal setup": "Formal setup", "worked example": "Worked example",
         "extensions and caveats": "Extensions and caveats",
         "practical interpretation": "Practical interpretation",
         "common mistakes and misconceptions": "Common mistakes and misconceptions"}


def figure_list(lines):
    """Title, draft caption, and source for each ID in the draft's figure list."""
    info, cur, inside = {}, None, False
    for ln in lines:
        m = re.match(r"^## (.+)$", ln)
        if m:
            inside = m.group(1).strip().lower() == "suggested figures, charts, and tables"
            continue
        if not inside:
            continue
        m = re.match(r"^- (ID|Title|Draft caption|Source): (.+)$", ln)
        if m:
            k, v = m.group(1), m.group(2).strip()
            if k == "ID":
                cur = info.setdefault(v, {})
            elif cur is not None:
                cur[k] = v.strip("`")
    return info


def other_chapter_number(fid):
    """Number of a figure or table placed in another chapter's draft ("Figure 10.6"), or None."""
    m = re.match(r"(?:fig|tbl):(ch\d\d|app[A-Z])-", fid)
    drafts = sorted(DRAFTS.glob(f"{m.group(1)}-*_draft.md")) if m else []
    if not drafts:
        return None
    label = m.group(1)[3] if m.group(1).startswith("app") else str(int(m.group(1)[2:]))
    counts = {"fig": 0, "tbl": 0}
    for ln in drafts[0].read_text(encoding="utf-8").splitlines():
        hit = re.match(r"^> ID: ((fig|tbl):\S+)", ln)
        if hit:
            counts[hit.group(2)] += 1
            if hit.group(1) == fid:
                return f"{label}.{counts[hit.group(2)]}"
    return None


def myth_cards(sec):
    """The "Common mistakes" list -> misconception/correction cards. Drafts write each item
    as "- Misconception: ... Correction: ..." (on one line, two, or four) or as a bold
    "**Misconception: ...**" line followed by "Correction: ..."."""
    parts = re.split(r"^(?:- )?\*{0,2}Misconception:\s*", sec, flags=re.M)
    if len(parts) < 2:
        return sec
    cards = []
    for item in parts[1:]:
        m = re.search(r"(?:^|\s)\*{0,2}Correction:\*{0,2}\s*", item, flags=re.M)
        myth, fix = (item[:m.start()], item[m.end():]) if m else (item, "")
        myth = " ".join(myth.split()).strip("* ")
        fix = " ".join(fix.split())
        card = f"::: {{.myth}}\n[Misconception]{{.mf-label}}\n\n{myth}\n"
        if fix:
            card += f"\n[Correction]{{.mf-label .fix}}\n\n{fix}\n"
        cards.append(card + ":::\n")
    return parts[0].rstrip() + "\n\n:::: {.myths}\n" + "\n".join(cards) + "::::\n\n"


def inline_md(s):
    """Draft code-span money/percent markup -> plain text (for captions)."""
    return re.sub(r"`((?:\\\$|\d)[^`\n]*)`", r"\1", s)


def colab_buttons(key):
    """The chapter's Open in Colab buttons, one row per lab, or "" until COLAB_LABS is set."""
    if not COLAB_LABS or not LABS.get(key[:4]):
        return ""
    base = COLAB_LABS.rstrip("/").replace("https://github.com/", "https://colab.research.google.com/github/")
    rows = []
    for lab in LABS[key[:4]]:
        src = (LABS_SRC / f"{lab}.py").read_text(encoding="utf-8")
        title = re.search(r"^# # (.+)$", src, flags=re.M).group(1)   # the notebook's own title
        rows.append(f'<div class="colab-row">\n'
                    f'  <a class="colab-btn" href="{base}/{lab}.ipynb" target="_blank" rel="noopener">'
                    f'&#9654; Open in Colab</a>\n'
                    f'  <span class="colab-note">{title}</span>\n</div>')
    return '```{=html}\n<div class="colab-labs">\n' + "\n".join(rows) + "\n</div>\n```"


def convert(key):
    src = DRAFTS / f"{key}_draft.md"
    out = SITE / "chapters" / f"{key}.qmd"
    figs = SITE / "chapters" / "_figures" / key[:4]
    text = src.read_text(encoding="utf-8")
    # The draft's "## Subtitle" section is the one-sentence line under the chapter title.
    lead = ""
    sub = re.search(r"^## Subtitle\n(.*?)(?=^## |^---|\Z)", text, flags=re.M | re.S)
    if sub:
        lead = " ".join(sub.group(1).split())
        text = text[:sub.start()] + text[sub.end():]
    elif text.startswith("# Chapter"):
        print(f"{key}: warning: no '## Subtitle' section; the page has no subtitle", file=sys.stderr)
    lines = text.splitlines()
    head = re.match(r"# (Chapter|Appendix) (\w+):", lines[0])
    num = head.group(2)                        # "5" for a chapter, "A" for an appendix
    anchor = f"ch{int(num):02d}" if head.group(1) == "Chapter" else f"app{num}"
    flist = figure_list(lines)

    # ---- keep only reader-facing sections ------------------------------------
    kept, skipping, notes, infoot = [], False, [], False
    for ln in lines:
        m = re.match(r"^## (.+)$", ln)
        if m:
            skipping = m.group(1).strip().lower() in DROP
        # "<!-- needs:appD -->" before a line holds it out until that appendix has a draft
        need = re.match(r"^<!-- needs:(app\w) -->\s*(.*)$", ln)
        if need:
            if not list(DRAFTS.glob(f"{need.group(1)}-*_draft.md")):
                continue
            ln = need.group(2)
        if not skipping:
            kept.append(ln)
            infoot = False
        elif re.match(r"^\[\^[^\]]+\]:", ln) or (infoot and ln.startswith(("    ", "\t"))):
            notes.append(ln)   # a footnote the prose cites, defined inside a dropped section
            infoot = True
        else:
            infoot = False
    kept += [""] + notes if notes else []

    # ---- figure callouts -> placeholders, numbered in order --------------------
    body, numbers, counts, missing, i = [], {}, {"fig": 0, "tbl": 0}, [], 0
    images = {}   # fid -> snippet text for figures the draft writes as ![caption](path){#fig:id}
    while i < len(kept):
        ln = kept[i]
        img = re.match(r"^!\[(.*)\]\((\S+?)\)\{#((?:fig|tbl):[\w-]+)\}\s*$", ln)
        if img:   # a finished image the draft links directly; copy it next to the snippets
            cap, path, fid = img.groups()
            kind = fid.split(":")[0]
            counts[kind] += 1
            numbers[fid] = f"{num}.{counts[kind]}"
            file = (src.parent / path).resolve()
            (figs / "img").mkdir(parents=True, exist_ok=True)
            shutil.copyfile(file, figs / "img" / file.name)
            title = flist.get(fid, {}).get("Title", "")
            alt = cap.replace('"', "'")
            label = "Figure" if kind == "fig" else "Table"
            head = f"{label} @@N@@." + (f" {title}." if title else "")
            images[fid] = (f'::: {{.photo}}\n![](_figures/{figs.name}/img/{file.name}){{fig-alt="{alt}"}}\n:::\n\n'
                           f'```{{=html}}\n<p class="fig-caption"><b>{head}</b> {inline_md(cap)}</p>\n```')
            body.append(f"@@FIG:{fid}@@")
            i += 1
            continue
        if re.match(r"^> \**Figure callout", ln):
            block = []
            while i < len(kept) and kept[i].startswith(">"):
                block.append(kept[i])
                i += 1
            fid = re.search(r"ID: (\S+)", "\n".join(block)).group(1)
            kind = fid.split(":")[0]
            counts[kind] += 1
            numbers[fid] = f"{num}.{counts[kind]}"
            if (figs / f"{fid.replace(':', '_')}.md").exists():
                body.append(f"@@FIG:{fid}@@")
                continue
            # no snippet: a table callout may keep the draft's own Markdown table
            j = i
            while j < len(kept) and not kept[j].strip():
                j += 1
            if kind == "tbl" and j < len(kept) and kept[j].startswith("|"):
                body.extend(kept[i:j])
                while j < len(kept) and kept[j].startswith("|"):
                    body.append(kept[j])
                    j += 1
                meta = flist.get(fid, {})
                cap = f"**Table @@N:{fid}@@. {meta.get('Title', '')}.**"
                if meta.get("Draft caption"):
                    cap += " " + inline_md(meta["Draft caption"])
                body += ["", f": {cap}"]
                i = j
                continue
            missing.append(fid)
            body.append(f"::: {{.callout-warning}}\nFigure not built yet: {fid}\n:::")
            continue
        body.append(ln)
        i += 1
    if missing and not PLACEHOLDERS:
        sys.exit(f"{key}: no snippet for {', '.join(missing)} (write site/chapters/_figures/{key[:4]}/<id>.md)")
    md = "\n".join(body)

    # ---- cross-references in the prose ---------------------------------------
    def xref(m):
        fid = m.group(1)
        if fid not in numbers:
            other = other_chapter_number(fid)
            if other:
                return ("Figure " if fid.startswith("fig:") else "Table ") + other
            print(f"{key}: warning: reference to unplaced {fid}", file=sys.stderr)
            return m.group(0)
        return ("Figure " if fid.startswith("fig:") else "Table ") + numbers[fid]
    md = re.sub(r"`?(?<![\w@])@((?:fig|tbl):[\w-]+)`?", xref, md)
    md = re.sub(r"@@N:(\S+?)@@", lambda m: numbers[m.group(1)], md)
    # "@sec:<id>" -> a link to the heading tagged {#sec:<id>}, named by that heading
    secs = {m.group(3): CANON.get(m.group(1).lower(), m.group(1)) + m.group(2)
            for m in re.finditer(r"^#+ ([^:\n]+?)(:.*?)? \{#sec:([\w-]+)\}$", md, flags=re.M)}
    md = re.sub(r"`@sec:([\w-]+)`", lambda m: f"see [{secs[m.group(1)]}](#sec-{m.group(1)})"
                if m.group(1) in secs else m.group(0), md)
    # "[text](#sec:<id>)" -> a link with the draft's own wording. An id that starts with this
    # chapter's anchor ("ch08-...") stays on the page; any other ("ch09-worked-case") points to
    # the page of the chapter or appendix it names.
    def sec_link(m):
        sid = m.group(1)
        if sid.startswith(anchor + "-"):
            if not re.search(rf"\{{#sec:{re.escape(sid)}\}}", md):
                print(f"{key}: warning: no heading tagged {{#sec:{sid}}}", file=sys.stderr)
            return f"(#sec-{sid})"
        pre = re.match(r"(ch\d\d|app[A-Z])-", sid)
        drafts = sorted(DRAFTS.glob(f"{pre.group(1)}-*_draft.md")) if pre else []
        if not drafts or f"{{#sec:{sid}}}" not in drafts[0].read_text(encoding="utf-8"):
            print(f"{key}: warning: link to unknown section {sid}", file=sys.stderr)
            return m.group(0)
        return f"({drafts[0].name.replace('_draft.md', '.qmd')}#sec-{sid})"
    md = re.sub(r"\(#sec:([\w-]+)\)", sec_link, md)
    md = re.sub(r"\{#sec:([\w-]+)\}", r"{#sec-\1}", md)

    # ---- formulas (code spans in the draft) ----------------------------------
    fpath = figs / "formulas.json"
    formulas = json.loads(fpath.read_text(encoding="utf-8")) if fpath.exists() else {}
    for k, v in formulas.get("display", {}).items():
        md = md.replace(f"\n`{k}`\n", f"\n$$\n{v}\n$$\n")
    for k, v in sorted(formulas.get("inline", {}).items(), key=lambda kv: -len(kv[0])):
        md = md.replace(f"`{k}`", f"${v}$")
    for k, v in formulas.get("plain", {}).items():
        md = md.replace(f"`{k}`", v)

    md = md.replace("`Needs verification:`", "[Needs verification:]{.verify}")   # open draft item, flagged
    md = re.sub(r"^- `([a-z ]+)`:", r"- **\1**:", md, flags=re.M)   # glossary terms
    md = re.sub(r"`(money|currency)`", r"*\1*", md)
    md = re.sub(r"`((?:\\\$|\d)[^`\n]*)`", r"\1", md)                # dollar amounts, percents
    leftover = re.findall(r"`[^`\n]+`", md)
    if leftover:
        print(f"{key}: code spans left as code (add to formulas.json to change):",
              sorted(set(leftover)), file=sys.stderr)

    # ---- headings and callouts -----------------------------------------------
    md = re.sub(r"^# (?:Chapter|Appendix) \w+: (.+)$", rf"# \1 {{#sec-{anchor}}}", md, count=1, flags=re.M)
    title = md.splitlines()[0] + "\n"
    md = re.sub(r"^## Main Development\n", "", md, flags=re.M | re.I)
    md = re.sub(r"^###? Section (\d+): (.+)$", rf"## {num}.\1 \2", md, flags=re.M)
    md = re.sub(r"^## Optional Exercises or Reflection Questions", "## Questions for reflection",
                md, flags=re.M | re.I)
    md = re.sub(r"^## Opening Intuition\n", "", md, flags=re.M | re.I)
    md = re.sub(r"^## ([^:\n]+)(:.*)?$",
                lambda m: f"## {CANON.get(m.group(1).strip().lower(), m.group(1))}{m.group(2) or ''}",
                md, flags=re.M)

    # The recurring sections become styled boxes (classes in styles.scss).
    def wrap(md, heading, label, cls):
        pat = re.compile(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", re.M | re.S | re.I)
        return pat.sub(lambda m: f'::: {{.{cls}}}\n## {label}\n'
                                 f'{m.group(1).strip()}\n:::\n\n', md)

    md = re.sub(r"- After this chapter, the reader should be able to (\w)",
                lambda m: "- " + m.group(1).upper(), md)
    if not re.search(r"^## Learning Goals\n+\S*[Aa]fter this chapter", md, flags=re.M | re.I):
        md = re.sub(r"^(## Learning Goals\n)", r"\1After this chapter, you should be able to:\n",
                    md, flags=re.M | re.I)
    # Keep every learning goal available without letting the list dominate the opening.
    goals = ""
    m = re.search(r"^## Learning Goals\n(.*?)(?=^## |\Z)", md, flags=re.M | re.S | re.I)
    if m:
        contents = m.group(1).strip().strip("-").strip()
        count = len(re.findall(r"^- ", contents, flags=re.M))
        label = f"Learning goals · {count} outcomes" if count else "Learning goals"
        goals = (f'<details class="chapter-goals">\n<summary>{label}</summary>\n\n'
                 f"{contents}\n\n</details>\n")
        md = md[:m.start()] + md[m.end():]
    md = wrap(md, "Big Idea", "The big idea", "big-idea")
    md = wrap(md, "Formal setup", "Formal setup", "formal-setup")
    md = wrap(md, "Key Takeaways", "Key takeaways", "takeaways")
    # "## Worked Example: <title> {#sec:id}" -> "## <title> {#sec-id .worked}": the styled label
    # above the heading already says "Worked example" (styles.scss), so the heading carries only
    # the title. Without an id the heading gets "sec-<anchor>-worked-example"; the table of
    # contents adds the label back from that id ending.
    def worked(m):
        kind = m.group(1).lower()
        title = (m.group(2) or "").strip()
        if not title:
            print(f"{key}: warning: worked {kind} heading has no title", file=sys.stderr)
            title = f"Worked {kind}"
        attrs = (m.group(3) or "").split()
        if not any(a.startswith("#") for a in attrs):
            attrs.insert(0, f"#sec-{anchor}-worked-{kind}")
        attrs += [".worked"] + ([".worked-case"] if kind == "case" else [])
        return f"## {title} {{{' '.join(attrs)}}}"
    md = re.sub(r"^## Worked (example|case)(?::\s*([^{\n]*?))?\s*(?:\{([^}]*)\})?$",
                worked, md, flags=re.M | re.I)
    md = re.sub(r"^(## Common mistakes and misconceptions\n)(.*?)(?=^## |^:::|\Z)",
                lambda m: m.group(1) + myth_cards(m.group(2)), md, flags=re.M | re.S)
    md = re.sub(r"^(## Questions for reflection\n)(.*?)(?=^## |^:::|\Z)",
                lambda m: m.group(1) + re.sub(r"^- ", "1. ", m.group(2), flags=re.M),
                md, flags=re.M | re.S)
    # Everything from the first end-of-chapter section on sits in one band.
    end = re.search(r"^(?:::: \{\.takeaways\}\n)?## (?:Extensions and caveats|Practical interpretation|"
                    r"Key takeaways|Common mistakes and misconceptions|Questions for reflection)$",
                    md, flags=re.M)
    if end:
        md = (md[:end.start()] + ":::::: {.chapter-end}\n[End of chapter]{.end-label}\n\n"
              + md[end.start():].rstrip() + "\n::::::\n")
    md = re.sub(r"\n---\n", "\n", md)   # draft section rules; the headings do this job online

    # ---- insert snippets -------------------------------------------------------
    def snippet(m):
        fid = m.group(1)
        text = images.get(fid) or (figs / f"{fid.replace(':', '_')}.md").read_text(encoding="utf-8")
        text = re.sub(r"@@N:(\S+?)@@", lambda m: numbers.get(m.group(1), "?"), text)   # another figure's number
        text = text.replace("@@DATA@@", DATA_REL).replace("@@N@@", numbers.get(fid, "?"))
        # One wrapper per figure, so the page can lay out title, figure, caption, and code alike.
        return f"::::::: {{.mbfig}}\n{text.strip()}\n:::::::"
    md = re.sub(r"@@FIG:(\S+?)@@", snippet, md)

    # Chapter opening: subtitle, expandable goals, then a quiet tool row (the chapter's Open in
    # Colab buttons, once the labs are public). The chart setup code runs here but shows
    # nothing: the pages show no code (decided 2026-12-03; the Python lives in the labs, A.4).
    tools = colab_buttons(key)
    setup = ""
    if "```{python}" in md:
        setup = (SHARED / "_setup.md").read_text(encoding="utf-8").replace("@@DATA@@", DATA_REL)
        if (figs / "_setup.md").exists():
            setup += "\n" + (figs / "_setup.md").read_text(encoding="utf-8")
    setup = setup.replace("```{python}\n", "```{python}\n#| include: false\n")
    opening = f"::: {{.chapter-subtitle}}\n{lead}\n:::\n\n" if lead else ""
    front = (opening + goals
             + (f"\n::: {{.chapter-tools}}\n{tools.strip()}\n:::\n" if tools.strip() else "")
             + (f"\n{setup.strip()}\n" if setup.strip() else ""))
    md = md.replace(title, title + "\n" + front + "\n", 1)

    header = (f"<!-- Generated by site/tools/md_to_qmd.py from {src.relative_to(SITE.parent).as_posix()}. "
              "Edit the draft or the snippets, not this file. -->\n\n")
    out.write_text(header + md + "\n", encoding="utf-8")
    print(f"wrote {out.relative_to(SITE.parent)} ({len(md.split())} words, "
          f"{counts['fig']} figures, {counts['tbl']} tables)")


if __name__ == "__main__":
    PLACEHOLDERS = "--placeholders" in sys.argv   # preview only: box in place of a missing snippet
    if "--original" in sys.argv:                   # the first-edition drafts, not the revised copies
        DRAFTS = SITE.parent / "textbook" / "chapters"
    keys = [a for a in sys.argv[1:] if a not in ("--placeholders", "--original")]
    if keys == ["--all"]:
        cfg = (SITE / "_quarto.yml").read_text(encoding="utf-8")
        keys = re.findall(r"chapters/((?:ch\d\d|app[A-Z])[\w-]+)\.qmd", cfg)
    for k in keys:
        convert(k)
