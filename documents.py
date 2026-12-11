"""Load corpus metadata and extract cited sections from Markdown and Javadoc."""
from html import unescape
import hashlib
import json
import re
from urllib.parse import quote

from collect import MODULES, ROOT, VERSION

LANGUAGES = ("Python", "C++", "C#", "Java", "JavaScript", "TypeScript")


def catalog():
    for module in MODULES:
        yield dict(language="Python", file=module + ".html", title=module, format="python-html",
                   url=f"https://docs.python.org/release/{VERSION}/library/{module}.html")
    yield from json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))


def source_path(doc):
    root = (ROOT / "corpus").resolve()
    path = (root / doc["file"]).resolve()
    if not path.is_relative_to(root):
        raise ValueError(f"Invalid corpus path: {path}")
    if "sha256" in doc and hashlib.sha256(path.read_bytes()).hexdigest() != doc["sha256"]:
        raise ValueError(f"Snapshot checksum mismatch: {path}")
    return path


def clean_line(line):
    line = re.sub(r"\{\{jsxref\([\"']([^\"']+)[\"'].*?\)\}\}", r"\1", line, flags=re.I)
    line = re.sub(r"\{\{[^{}]*\}\}", "", line)
    line = re.sub(r"<xref:([^?>]+)(?:\?[^>]+)?>", r"\1", line)
    line = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", line)
    return line.replace("**", "").strip()


def markdown_sections(doc, text):
    lines = text.splitlines()
    first = lines.index("---", 1) + 1 if lines and lines[0].strip() == "---" else 0
    headings, body = [], []
    start = first + 1
    fence = None

    def section():
        title = " / ".join(x[1] for x in headings) or doc["title"]
        link = doc["url"]
        if "github.com/" in link:
            link += f"#L{start}"
        elif headings and doc["url"].startswith("https://learn.microsoft.com/en-us/cpp/"):
            member = next((h for level, h in reversed(headings) if level == 2), "")
            if member:
                link += "#" + quote(re.sub(r"[^\w -]", "", member.lower()).replace(" ", "-"))
        return title, link, "\n".join(body).strip()

    for number, line in enumerate(lines[first:], first + 1):
        marker = re.match(r"^\s*(\x60{3,}|~{3,})", line)
        if marker:
            char = marker[1][0]
            if fence is None:
                fence = char
            elif fence == char:
                fence = None
            continue
        if fence:
            body.append(line)
            continue
        heading = re.match(r"^(#{1,6})\s+(.+)", line)
        if heading:
            if body:
                yield section()
            depth = len(heading[1])
            headings = [(level, name) for level, name in headings if level < depth]
            name = re.sub(r"<[^>]+>", "", heading[2]).replace(chr(96), "").strip()
            headings.append((depth, name))
            body = []
            start = number
        elif not re.match(r"^\s*(:::|\[!INCLUDE|>\s*\[!|<!--|#\[)", line, re.I):
            body.append(clean_line(line))
    if body:
        yield section()


def javadoc_sections(doc, text):
    # Only documentation comments enter the index. Keep the declaration name and
    # a line link back to the upstream source for inspection.
    for comment in re.finditer(r"/\*\*(.*?)\*/", text, re.S):
        after = text[comment.end():comment.end()+700]
        declaration = re.sub(r"^\s*(?:@[\w.]+(?:\([^\n]*\))?\s*)*", "", after)
        declaration = re.split(r"[{;]", declaration, maxsplit=1)[0].strip()
        if not declaration or re.search(r"\bprivate\b", declaration):
            continue
        symbol = re.search(r"\b(?:class|interface|enum|record)\s+(\w+)", declaration)
        is_type = symbol is not None
        if not symbol:
            symbol = re.search(r"\b(\w+)\s*\(", declaration)
        if not symbol:
            continue
        raw = re.sub(r"(?m)^\s*\* ?", "", comment[1])
        raw = re.sub(r"\{@(?:code|literal|linkplain|link)\s+([^{}]+)\}", r"\1", raw)
        raw = re.sub(r"</?(?:p|li|pre|br|ul|ol|blockquote)\b[^>]*>", "\n", raw, flags=re.I)
        raw = re.sub(r"</?(?:b|i|em|tt|a|strong|code|table|tr|td|th|sup)\b[^>]*>", "", raw, flags=re.I)
        raw = re.sub(r"(?m)^@(?:author|since|see|serial)\b.*$", "", raw)
        if raw.strip():
            line = text.count("\n", 0, comment.start()) + 1
            name = symbol[1]
            if not is_type and name == doc["title"].rsplit(".", 1)[-1]:
                name += " constructor"
            yield name, doc["url"] + f"#L{line}", unescape(raw).strip()
