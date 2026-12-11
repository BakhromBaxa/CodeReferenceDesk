"""Run the presenter's six language questions through the live HTTP endpoint."""
import argparse
import json
from urllib.request import Request, urlopen

QUESTIONS = {
    "Python": "What is pandas?",
    "C++": "What does vector::capacity return?",
    "C#": "What is the default value of a nullable value type?",
    "Java": "Does ArrayList permit null elements?",
    "JavaScript": "What does Array.prototype.map return?",
    "TypeScript": "What does the keyof operator produce for an object type?",
}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:8765")
    args = parser.parse_args()
    for language, question in QUESTIONS.items():
        request = Request(args.base_url.rstrip("/") + "/api/ask",
                          data=json.dumps(dict(question=question, language=language)).encode(),
                          headers={"Content-Type": "application/json"})
        with urlopen(request, timeout=150) as response:
            result = json.load(response)
        print(json.dumps({"question": question, **result}, ensure_ascii=False), flush=True)
