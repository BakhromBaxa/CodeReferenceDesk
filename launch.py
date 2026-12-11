"""Start the local LLM and the browser app. Ctrl+C closes both."""
import argparse
import shutil
import socket
import subprocess
import time
from urllib.error import URLError
from urllib.request import urlopen

from encoder import INDEX, ROOT
from serve import serve


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    bundled = ROOT / "assets" / "llama" / "llama-server.exe"
    exe = str(bundled) if bundled.exists() else shutil.which("llama-server")
    weights = ROOT / "assets" / "qwen.gguf"
    if not exe or not weights.exists():
        raise SystemExit("Model or llama-server missing. See README.md and run setup_assets.py.")
    if not INDEX.is_file():
        raise SystemExit("Missing index. Run ingest.py first.")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    endpoint = f"http://127.0.0.1:{port}"
    command = [exe, "-m", str(weights), "--alias", "pydesk", "--host", "127.0.0.1",
               "--port", str(port), "-c", "4096", "-np", "1", "-t", "4"]
    print("Loading Qwen2.5-1.5B-Instruct on the CPU…", flush=True)
    with (ROOT / "model.log").open("w", encoding="utf-8") as log:
        proc = subprocess.Popen(command, stdout=log, stderr=log)
        try:
            for _ in range(180):
                if proc.poll() is not None:
                    raise RuntimeError("The model stopped. See model.log for details.")
                try:
                    with urlopen(endpoint + "/health", timeout=1) as response:
                        if response.status == 200:
                            break
                except (URLError, TimeoutError):
                    time.sleep(1)
            else:
                raise RuntimeError("Timed out loading the model. See model.log.")
            serve(endpoint, args.port, not args.no_browser)
        except KeyboardInterrupt:
            print("Closing the reference desk.")
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()


if __name__ == "__main__":
    main()
