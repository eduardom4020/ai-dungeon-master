"""Wiki formats other than the "ideal" one (Markdown pages, Markdown links,
## sections), turned into it at ingestion time so everything downstream
(sections, links, RAG, session development) works unchanged.

  - MediaWiki XML export (Special:Export, Fandom/Wikipedia dumps): one .xml
    file, many pages. Article pages (namespace 0) only; talk, user,
    category, file and template pages are skipped; #REDIRECT pages become
    aliases of their target.
  - Wikitext pages (.wiki/.mediawiki files, or .txt/.md files that are
    really wikitext, e.g. copy-pasted from a MediaWiki editor).

Wikitext -> Markdown: == headings == -> ## sections, {{Infobox ...}} -> fact
lines (kept: they hold where people are, what they are), other templates and
<ref> notes dropped, tables -> lines, [[Category:X]] -> a "Categories:" line,
[[File:...]] dropped, '''bold'''/''italic'' -> plain, [[links|labels]] kept
(the ingestion already reads wiki links).

(Test 2, Nov 30: a MediaWiki export of "The Ledger of Unmapped Places" was
read as "no wiki pages" before this.)
"""
import re
import xml.etree.ElementTree as ET
from pathlib import Path

TEXT_SUFFIXES = (".md", ".markdown", ".txt")
WIKITEXT_SUFFIXES = (".wiki", ".mediawiki", ".wikitext")
XML_SUFFIXES = (".xml",)
ALL_SUFFIXES = TEXT_SUFFIXES + WIKITEXT_SUFFIXES + XML_SUFFIXES

_REDIRECT = re.compile(r"^\s*#REDIRECT\s*\[\[([^\]|#]+)", re.I)


def read_pages(path: Path, rel: str) -> list:
    """[(relative name, markdown text)] for one file (an XML export gives many)."""
    suffix = path.suffix.lower()
    raw = path.read_text(encoding="utf-8", errors="replace")
    if suffix in XML_SUFFIXES:
        return _mediawiki_export(raw, rel) if _is_mediawiki_export(raw) else []
    if suffix in WIKITEXT_SUFFIXES or (suffix in TEXT_SUFFIXES and looks_like_wikitext(raw)):
        if _REDIRECT.match(raw):
            return []
        title = re.sub(r"\.[^.]+$", "", rel.split("/")[-1]).replace("_", " ")
        return [(re.sub(r"\.[^./]+$", ".md", rel), wikitext_to_markdown(title, raw))]
    return [(rel, raw)]


def looks_like_wikitext(text: str) -> bool:
    """MediaWiki markup, not Markdown: == headings ==, '''bold''', templates."""
    if text.lstrip().startswith("---") or re.search(r"^#{1,3} \S", text, re.M):
        return False  # Markdown header block or Markdown headings
    marks = (len(re.findall(r"^={2,}[^=\n]+={2,}\s*$", text, re.M))
             + len(re.findall(r"'''[^'\n]+'''", text))
             + len(re.findall(r"\{\{[^}]+\}\}", text, re.S))
             + len(re.findall(r"\[\[Category:", text)))
    return marks >= 2


def _is_mediawiki_export(raw: str) -> bool:
    return bool(re.search(r"<mediawiki[\s>]", raw[:2000]))


def _mediawiki_export(raw: str, rel: str) -> list:
    root = ET.fromstring(raw)
    ns = root.tag.split("}")[0] + "}" if root.tag.startswith("{") else ""
    pages, redirects = [], {}
    for page in root.iter(f"{ns}page"):
        title = (page.findtext(f"{ns}title") or "").strip()
        space = (page.findtext(f"{ns}ns") or "0").strip()
        texts = page.findall(f".//{ns}revision/{ns}text")
        text = (texts[-1].text or "") if texts else ""  # the latest revision
        if not title or space != "0":
            continue
        red = page.find(f"{ns}redirect")
        target = red.get("title") if red is not None else (_REDIRECT.match(text).group(1) if _REDIRECT.match(text) else "")
        if target:
            redirects.setdefault(target.strip(), []).append(title)
            continue
        pages.append((title, text))
    base = re.sub(r"\.[^.]+$", "", rel)
    out = []
    for title, text in pages:
        aliases = redirects.get(title, [])
        md = wikitext_to_markdown(title, text)
        if aliases:
            md = f"---\naliases: {', '.join(aliases)}\n---\n" + md
        out.append((f"{base}/{_safe(title)}.md", md))
    return out


def _safe(title: str) -> str:
    return re.sub(r"[\\/:*?\"<>|]", "-", title).strip()


# ---- wikitext -> markdown -------------------------------------------------------
def _templates(text: str):
    """Yields (start, end, inner) for each top-level {{...}}, nesting-aware."""
    i, n = 0, len(text)
    while i < n:
        start = text.find("{{", i)
        if start < 0:
            return
        depth, j = 0, start
        while j < n:
            if text.startswith("{{", j):
                depth += 1
                j += 2
            elif text.startswith("}}", j):
                depth -= 1
                j += 2
                if depth == 0:
                    break
            else:
                j += 1
        yield start, j, text[start + 2:j - 2]
        i = j


def _template_to_text(inner: str) -> str:
    """An infobox (or any template with named fields) -> fact lines; other
    templates ({{citation needed}}, {{stub}}) -> nothing."""
    parts = _split_top(inner, "|")
    name = parts[0].strip()
    fields = [p for p in parts[1:] if "=" in p]
    if not fields or not re.match(r"(?i)infobox|character|person|place|location|organi[sz]ation|item|"
                                  r"company|city|phenomenon|faction", name):
        return ""
    lines = []
    for f in fields:
        k, _, v = f.partition("=")
        k, v = k.strip().replace("_", " "), v.strip()
        if v and not re.match(r"(?i)image|caption|map|logo", k):
            lines.append(f"- {k}: {v}")
    kind = re.sub(r"(?i)^infobox\s*", "", name).strip()
    return (f"{kind.capitalize()}.\n" if kind else "") + "\n".join(lines) + "\n\n"


def _split_top(text: str, sep: str) -> list:
    """Split on sep, but not inside [[...]] or {{...}}."""
    out, depth, cur, i = [], 0, [], 0
    while i < len(text):
        two = text[i:i + 2]
        if two in ("[[", "{{"):
            depth += 1
            cur.append(two)
            i += 2
            continue
        if two in ("]]", "}}"):
            depth -= 1
            cur.append(two)
            i += 2
            continue
        if text[i] == sep and depth == 0:
            out.append("".join(cur))
            cur = []
        else:
            cur.append(text[i])
        i += 1
    out.append("".join(cur))
    return out


def _table_to_lines(table: str) -> str:
    rows, row = [], []
    for line in table.splitlines()[1:]:
        line = line.strip()
        if line.startswith("|}"):
            break
        if line.startswith("|+"):
            rows.append([line[2:].strip()])
        elif line.startswith("|-"):
            if row:
                rows.append(row)
            row = []
        elif line.startswith(("!", "|")):
            sep = "!!" if line.startswith("!") else "||"
            cells = [c.strip() for c in line[1:].split(sep)]
            row += [c.split("|", 1)[-1].strip() if re.match(r"^[a-z]+=", c) else c for c in cells]
    if row:
        rows.append(row)
    return "\n".join("- " + " | ".join(c for c in r if c) for r in rows if any(r)) + "\n"


def wikitext_to_markdown(title: str, text: str) -> str:
    text = re.sub(r"__[A-Z]+__", "", text)                       # __NOTOC__ ...
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"<ref[^>/]*/>", "", text)
    text = re.sub(r"<ref[^>]*>.*?</ref>", "", text, flags=re.S)
    # templates: infoboxes -> facts, the rest dropped (innermost-safe: top level only)
    out, last = [], 0
    for s, e, inner in _templates(text):
        out.append(text[last:s])
        out.append(_template_to_text(inner))
        last = e
    out.append(text[last:])
    text = "".join(out)
    # tables
    text = re.sub(r"^\{\|.*?^\|\}", lambda m: _table_to_lines(m.group(0)), text, flags=re.S | re.M)
    categories = [c.strip() for c in re.findall(r"\[\[Category:([^\]|]+)(?:\|[^\]]*)?\]\]", text, flags=re.I)]
    text = re.sub(r"\[\[Category:[^\]]*\]\]", "", text, flags=re.I)
    text = re.sub(r"\[\[(?:File|Image|Media):(?:[^\[\]]|\[\[[^\]]*\]\])*\]\]", "", text, flags=re.I)
    text = re.sub(r"\[https?://\S+(?:\s+([^\]]+))?\]", lambda m: m.group(1) or "", text)  # external links
    # numbered lists (wikitext "#"), definition lists, indents -- BEFORE the
    # headings become Markdown "##"
    text = re.sub(r"^#+(?!\s*REDIRECT)\s*", "1. ", text, flags=re.M)
    text = re.sub(r"^[:;]+\s*", "", text, flags=re.M)
    # headings: == H == -> ## H, === H === -> ### H ...
    text = re.sub(r"^(={2,6})\s*(.+?)\s*\1\s*$", lambda m: "#" * len(m.group(1)) + " " + m.group(2), text, flags=re.M)
    text = re.sub(r"^=\s*(.+?)\s*=\s*$", r"## \1", text, flags=re.M)
    # quotes and inline markup
    text = re.sub(r"<blockquote>\s*(.*?)\s*</blockquote>", lambda m: "> " + m.group(1).replace("\n", " "),
                  text, flags=re.S)
    text = re.sub(r"<br\s*/?>", "\n", text)
    text = re.sub(r"</?[a-zA-Z][^>]*>", "", text)
    text = text.replace("'''", "").replace("''", "")
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    md = f"# {title}\n\n{text}\n"
    if categories:
        md += f"\nCategories: {', '.join(categories)}.\n"
    return md
