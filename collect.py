"""Restore the pinned Python archive and the language sources listed in sources.json."""
import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import Request, urlopen, urlretrieve
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
VERSION = "3.12.10"
URL = f"https://www.python.org/ftp/python/doc/{VERSION}/python-{VERSION}-docs-html.zip"
DIGEST = "1e30fe98dcd9f089bc2084a90a4ec3b36c1359e08d671ca2aa58397dd193bb92"
MODULES = """array base64 binascii bisect bz2 calendar cmath codecs collections
collections.abc colorsys configparser copy csv dataclasses datetime decimal difflib
enum filecmp fileinput fnmatch fractions functools glob graphlib gzip heapq html
html.entities html.parser io itertools json locale lzma math mimetypes numbers
operator os.path pathlib plistlib pprint queue random re reprlib sqlite3 statistics
string stringprep struct textwrap time timeit tomllib types typing unicodedata
uuid wave xml.dom xml.dom.minidom xml.etree.elementtree xml.sax zipfile zlib
zoneinfo""".split()


def collect(archive):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("The documentation archive does not match Python 3.12.10.")
    folder = ROOT / "corpus"
    folder.mkdir(exist_ok=True)
    prefix = f"python-{VERSION}-docs-html/"
    with ZipFile(archive) as source:
        for module in MODULES:
            name = module + ".html"
            (folder / name).write_bytes(source.read(prefix + "library/" + name))
        (ROOT / "PYTHON-DOCS-LICENSE.txt").write_bytes(source.read(prefix + "_sources/license.rst.txt"))
    print(f"Collected {len(MODULES)} HTML articles into {folder}.")


def collect_language_sources():
    docs = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))
    corpus = (ROOT / "corpus").resolve()
    for doc in docs:
        path = (corpus / doc["file"]).resolve()
        if not path.is_relative_to(corpus):
            raise ValueError(f"Invalid corpus path: {path}")
        if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == doc["sha256"]:
            continue
        if not doc.get("download"):
            raise ValueError(f"Restore the original local file {doc['file']} before indexing.")
        request = Request(doc["download"], headers={"User-Agent": "Code-Reference-Desk/2"})
        with urlopen(request, timeout=45) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != doc["sha256"]:
            raise ValueError(f"Upstream content changed for {doc['file']}. Use the bundled snapshot.")
        path.parent.mkdir(exist_ok=True, parents=True)
        with TemporaryDirectory(dir=path.parent) as temp:
            copy = Path(temp) / "download"
            copy.write_bytes(data)
            copy.replace(path)
    print(f"Restored or verified {len(docs)} manifest documents.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Use an existing official HTML archive.")
    parser.add_argument("--manifest-only", action="store_true", help="Skip the Python release archive.")
    args = parser.parse_args()
    if args.manifest_only:
        pass
    elif args.archive:
        collect(args.archive)
    else:
        with TemporaryDirectory() as temp:
            archive = Path(temp) / "docs.zip"
            urlretrieve(URL, archive)
            collect(archive)
    collect_language_sources()
