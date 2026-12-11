# Code Reference Desk

A local Python RAG chatbot for programming-language types, collections, and APIs. Choose Python, C++, C#, Java, JavaScript, or TypeScript before asking a question. The server searches that collection and passes up to three cited excerpts to Qwen2.5-1.5B-Instruct. The browser shows the answer, source passages, and links.

## Run the portable Windows demo

1. Extract the entire Windows x64 ZIP into a writable folder with about 2 GB available.
2. Double-click **Start Demo.cmd** and keep the terminal open. The local app opens in your browser. Python, its packages, the CPU model runtime, weights, documents, and index are included.
3. Select a language, click an example, and press **Ask question**. Expand **Retrieved passages** to inspect the evidence. The source text is available offline. External source links require a connection.
4. Press Ctrl+C in the terminal to end the demo. If the default port is occupied, run `"Start Demo.cmd" --port 8772` in Command Prompt. Use the address shown in the terminal.

## Contents of the index

| Language | Documents | Passages | Source and scope |
| --- | ---: | ---: | --- |
| Python | 177 | 6,721 | Python reference and tutorials, pandas, NumPy, Matplotlib and Requests |
| C++ | 54 | 3,689 | Microsoft Learn language fundamentals, smart pointers, lambdas and standard-library APIs |
| C# | 46 | 700 | .NET guides on types, operators, exceptions, LINQ and asynchronous programming |
| Java | 54 | 3,375 | OpenJDK 21 Javadoc covering collections, streams, dates, I/O and concurrency |
| JavaScript | 77 | 1,851 | MDN guides and APIs covering functions, closures, promises, JSON and built-in objects |
| TypeScript | 47 | 782 | TypeScript Handbook, utility types, declarations and compiler options |
| **Total** | **455** | **17,118** | Six independently searchable collections |

The project bundles the indexed snapshots. The manifest records each additional document’s URL and SHA-256 digest. Source links identify the upstream release, commit, or documentation edition where available. The standard-library pages come from the Python 3.12.10 documentation archive.

## Source installation

Use Python 3.11 or 3.12 in a virtual environment. From the extracted source folder:

```shell
python -m pip install -r requirements.txt
python setup_assets.py
python launch.py
```

The source ZIP contains the prebuilt index and documents. The first setup downloads the encoder files, about 1.12 GB of Qwen weights, and the Windows x64 CPU server. On another operating system, install a compatible native llama.cpp build with `llama-server` on PATH. Windows x64 was used for the live run.

## Add another document

Save your document as UTF-8 Markdown. Supply a meaningful title, one of the six language names, and a link where readers can inspect the source. For example, for a TypeScript document stored locally as **my-notes.md**, replace the example URL with the real one.

```shell
python add_document.py my-notes.md --language TypeScript --title "Project type conventions" --url https://example.org/project/type-conventions
python ingest.py
python launch.py
```

Close the app before rebuilding and restart it afterward. In the portable folder, substitute `runtime\python.exe` for `python`. The registration command copies the file into the corpus and records its checksum. Keep that local source with the project. Existing entries with the same language and citation URL must be updated explicitly. The LLM weights are reused.

## Offline process

`collect.py` restores the original release archive and the manifest documents. `python collect.py --manifest-only` checks the manifest files and downloads missing upstream snapshots. You can rebuild without network access from the bundled files with `python ingest.py`.

`documents.py` reads Markdown headings and code blocks, or extracts comments and names from Javadoc. `ingest.py` extracts article text and API descriptions from Python and Sphinx HTML, preserving source anchors. It splits long sections into windows of up to 115 words with 20 words of overlap. Extracted passages keep their language, title, section, and upstream URL. `encoder.py` embeds the title, section, and text using the pretrained Model2Vec potion-base-8M model. Ingestion builds a temporary SQLite database, then replaces the old index after the build succeeds.

## Online process

`serve.py` and `desk.html` expose the local chat. `chat.py` loads normalized 256-dimensional vectors and builds a BM25 term index per language. Retrieval combines cosine similarity, a length-normalized BM25 score, and identifier bonuses. It penalizes navigational sections such as “See also.” For a definition that matches a documented package or API name, the answer uses its overview excerpts. Other questions use up to three ranked passages. A best adjusted score below 0.44 yields an insufficient-evidence response.

The answer model runs locally through llama.cpp. The language, answer status, timing, and excerpts appear with each response. The displayed cosine value measures only vector similarity. The optional follow-up control adds the previous question. Switching languages clears that context. The API accepts JSON at `POST /api/ask` with `question`, optional `previous`, and `language`. Omitting the language selects Python. `GET /api/info` returns the live collection counts.

## Presentation and evidence

Open **CodeReferenceDesk.pptx** for the presentation and speaker notes. **LIVE-DEMO.md** contains the presenter script. With the app running, `python demo.py --base-url http://127.0.0.1:8765` sends one question per language through the HTTP API and prints each answer and its source passages.

The collections cover selected topics. Some upstream Markdown points to external examples, and extraction omits unresolved include directives. The generator can misread a passage, especially when different methods discuss similar terms. Inspect the cited excerpts for the specific claim. The demo questions illustrate behavior and do not establish an overall accuracy rate.

## Attribution

- Python Software Foundation and contributors. [Python 3.12.10 reference](https://docs.python.org/release/3.12.10/library/).
- The Python collection includes [pandas](https://pandas.pydata.org/pandas-docs/version/3.0/), [NumPy](https://numpy.org/doc/2.3/), [Matplotlib](https://matplotlib.org/3.10.0/) and [Requests](https://github.com/psf/requests/tree/v2.32.5). Their notices accompany the snapshots.
- Microsoft and contributors. [C++ standard library](https://learn.microsoft.com/en-us/cpp/standard-library/) and [.NET documentation](https://github.com/dotnet/docs).
- OpenJDK contributors. [OpenJDK 21 updates](https://github.com/openjdk/jdk21u).
- MDN contributors. [MDN Web Docs](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference) and [source repository](https://github.com/mdn/content). Prose attribution and license terms are included in `notices/`.
- Microsoft and TypeScript contributors. [TypeScript Handbook](https://www.typescriptlang.org/docs/handbook/intro.html).
- Minish Lab. [potion-base-8M](https://huggingface.co/minishlab/potion-base-8M). Qwen. [Qwen2.5-1.5B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF). ggml-org. [llama.cpp b7720](https://github.com/ggml-org/llama.cpp/releases/tag/b7720).

Each manifest entry identifies its original source. The ingestion process extracts, cleans, and segments the texts. Upstream notices accompany the source files and the bundled dependencies.
