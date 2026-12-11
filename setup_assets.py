"""Fetch the pinned embedding and generation assets for a source checkout."""
import hashlib
import platform
import shutil
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
ENC = "https://huggingface.co/minishlab/potion-base-8M/resolve/bf8b056651a2c21b8d2565580b8569da283cab23/"
FILES = {
    "config.json": "2a6ac0e9aaa356a68a5688070db78fc3a464fefe85d2f06a1905ce3718687553",
    "model.safetensors": "f65d0f325faadc1e121c319e2faa41170d3fa07d8c89abd48ca5358d9a223de2",
    "modules.json": "a68dcbed0429dcdd5bfdca92b0b03cc30d09122c0a3fcf4758787d4b244e45b2",
    "tokenizer.json": "e67e803f624fb4d67dea1c730d06e1067e1b14d830e2c2202569e3ef0f70bb50",
}
QWEN = ("https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/"
        "dd26da440ef0330c47919d1ecae0966d24022222/qwen2.5-1.5b-instruct-q4_k_m.gguf")
LLAMA = "https://github.com/ggml-org/llama.cpp/releases/download/b7720/llama-b7720-bin-win-cpu-x64.zip"


def digest(path):
    with path.open("rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()


def download(url, path, expected):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_file() and digest(path) == expected:
        return
    print("Downloading", path.name, flush=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as temp:
        part = Path(temp) / "download"
        request = Request(url, headers={"User-Agent": "Python-Reference-Desk/1.0"})
        with urlopen(request, timeout=90) as response, part.open("wb") as out:
            shutil.copyfileobj(response, out)
        if digest(part) != expected:
            raise ValueError(f"Checksum mismatch for {path.name}. Retry the download.")
        part.replace(path)


def main():
    for name, sha in FILES.items():
        download(ENC + name, ASSETS / "encoder" / name, sha)
    download(QWEN, ASSETS / "qwen.gguf", "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e")
    if platform.system() == "Windows" and platform.machine().lower() in {"amd64", "x86_64"}:
        with tempfile.TemporaryDirectory() as temp:
            package = Path(temp) / "llama.zip"
            download(LLAMA, package, "51745995560047a7212961d3a4cc67504d9ca7bee722f6b100714fe1c0dfb897")
            with ZipFile(package) as archive:
                archive.extractall(ASSETS / "llama")
    else:
        print("Install llama-server for your platform and place it on PATH.")


if __name__ == "__main__":
    main()
