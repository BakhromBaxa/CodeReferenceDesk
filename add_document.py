"""Register a local Markdown document for the next offline index build."""
import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlparse

from documents import LANGUAGES, ROOT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="UTF-8 Markdown file")
    parser.add_argument("--language", choices=LANGUAGES, required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--url", required=True, help="Original source URL for citations")
    args = parser.parse_args()
    url = urlparse(args.url)
    if url.scheme not in {"https", "http"} or not url.hostname or not args.title.strip():
        parser.error("Provide a title and an http(s) source URL.")
    data = args.file.read_bytes()
    if args.file.suffix.lower() != ".md" or not data.decode("utf-8-sig").strip():
        parser.error("Provide a nonempty UTF-8 .md file.")
    digest = hashlib.sha256(data).hexdigest()
    manifest = ROOT / "sources.json"
    docs = json.loads(manifest.read_text(encoding="utf-8"))
    if any(d["language"] == args.language and d["url"] == args.url for d in docs):
        parser.error("A document with this language and source URL is already registered.")
    filename = f"custom/{digest}.md"
    path = ROOT / "corpus" / filename
    path.parent.mkdir(exist_ok=True)
    docs.append(dict(language=args.language, title=args.title.strip(), format="markdown",
                     file=filename, url=args.url, sha256=digest))
    with TemporaryDirectory(dir=ROOT) as temp:
        temp = Path(temp)
        copy = temp / "source.md"
        copy.write_bytes(data)
        copy.replace(path)
        new_manifest = temp / "sources.json"
        new_manifest.write_text(json.dumps(docs, indent=2) + "\n", encoding="utf-8")
        new_manifest.replace(manifest)
    print("Document registered. Run ingest.py and restart the chatbot.")


if __name__ == "__main__":
    main()
