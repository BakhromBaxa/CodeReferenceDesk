"""Offline ingestion for six programming language collections."""
import json
import re
import sqlite3
import tempfile
from collections import Counter
from urllib.parse import quote
from itertools import groupby, islice
from pathlib import Path

from lxml import html

from documents import LANGUAGES, catalog, javadoc_sections, markdown_sections, source_path
from encoder import INDEX, MODEL_REV, ROOT, embed, load_encoder

BLOCKS = {"h1", "h2", "h3", "h4", "p", "pre", "dt", "li", "table"}
WORDS = 115
OVERLAP = 20


def article(path, article_only=False):
    tree = html.document_fromstring(path.read_bytes(), parser=html.HTMLParser(encoding="utf-8"))
    bodies = tree.xpath("//article[contains(@class,'bd-article')]") if article_only else []
    if not bodies:
        bodies = tree.xpath("//div[@role='main'] | //main")
    if not bodies:
        raise ValueError(f"No article content in {path}")
    body = bodies[0]
    for link in body.xpath(".//a[contains(@class,'headerlink')]"):
        link.drop_tree()
    return body


def blocks(body):
    for node in body.iter():
        if node.tag not in BLOCKS:
            continue
        if node.tag == "li" and any(child.tag in BLOCKS for child in node.iterdescendants()):
            continue
        if any(parent.tag in {"pre", "table", "p", "dt"} for parent in node.iterancestors()):
            continue
        text = node.text_content().strip()
        if not text or text.startswith("Source code:"):
            continue
        anchor = ""
        for parent in (node, *node.iterancestors()):
            if parent.tag in {"dt", "section"} and parent.get("id"):
                anchor = parent.get("id")
                break
            if parent.tag == "dd":
                terms = parent.xpath("preceding-sibling::dt[@id][1]")
                if terms:
                    anchor = terms[0].get("id")
                    break
        if node.tag != "pre":
            text = " ".join(text.split())
        yield anchor, text


def python_sections(doc, path):
    sphinx = doc["format"] == "sphinx-html"
    body = article(path, sphinx)
    if overview := doc.get("overview"):
        paragraphs = [" ".join(p.text_content().split()) for p in body.xpath(".//p")]
        selected = [next(p for p in paragraphs if p.startswith(prefix)) for prefix in overview["paragraphs"]]
        if len(selected) > 1:
            selected = [re.split(r"(?<=[.!?])\s+", p, maxsplit=1)[0] for p in selected]
        yield "Overview / " + overview["name"], doc["url"], "\n\n".join(selected)
    if sphinx:
        for term in body.xpath(".//dt[@id][contains(@class,'sig-object')]"):
            description = term.xpath("following-sibling::dd[1]/p[position() <= 2]")
            if description:
                symbol = term.get("id")
                summary = " ".join(" ".join(p.text_content().split()) for p in description)
                yield "Overview / " + symbol, doc["url"] + "#" + quote(symbol), summary
    for anchor, group in groupby(blocks(body), key=lambda item: item[0]):
        text = "\n\n".join(content for _, content in group)
        if sphinx and text.strip().casefold() in {doc["title"].casefold(), anchor.casefold()}:
            continue
        yield anchor, doc["url"] + ("#" + quote(anchor) if anchor else ""), text


def passages(doc):
    path = source_path(doc)
    if doc["format"] in {"python-html", "sphinx-html"}:
        sections = python_sections(doc, path)
    else:
        parser = {"markdown": markdown_sections, "javadoc": javadoc_sections}[doc["format"]]
        sections = parser(doc, path.read_text(encoding="utf-8-sig"))
    for anchor, url, text in sections:
        words = list(re.finditer(r"\S+", text))
        for start in range(0, len(words), WORDS - OVERLAP):
            end = min(start + WORDS, len(words))
            segment = text[words[start].start():words[end-1].end()]
            yield doc["language"], doc["title"], anchor, url, segment
            if end == len(words):
                break


def main():
    docs = list(catalog())
    file_counts = Counter(doc["language"] for doc in docs)
    if set(file_counts) != set(LANGUAGES):
        raise ValueError("Expected all six language collections.")
    model = load_encoder()
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        output = Path(temp) / "new.sqlite3"
        db = sqlite3.connect(output)
        try:
            db.execute("CREATE TABLE passage(language TEXT, module TEXT, anchor TEXT, url TEXT, body TEXT, vector BLOB)")
            db.execute("CREATE TABLE metadata(value TEXT)")
            def all_rows():
                for doc in docs:
                    seen = False
                    for row in passages(doc):
                        seen = True
                        yield row
                    if not seen:
                        raise ValueError(f"No extractable text in {doc['file']}")
            rows = all_rows()
            count = 0
            counts = Counter()
            while batch := list(islice(rows, 128)):
                texts = [f"{module} {anchor} {body}" for _, module, anchor, _, body in batch]
                vectors = embed(model, texts)
                db.executemany("INSERT INTO passage VALUES(?,?,?,?,?,?)", [
                    (*row, vector.tobytes()) for row, vector in zip(batch, vectors, strict=True)])
                count += len(batch)
                counts.update(row[0] for row in batch)
            collections = {lang: dict(documents=file_counts[lang], passages=counts[lang]) for lang in LANGUAGES}
            metadata = dict(version="2", documents=len(docs), passages=count, languages=collections,
                            dimensions=vectors.shape[1], encoder=MODEL_REV, schema=2)
            db.execute("INSERT INTO metadata VALUES(?)", (json.dumps(metadata),))
            db.commit()
        finally:
            db.close()
        output.replace(INDEX)
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
