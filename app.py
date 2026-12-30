"""The demo page: ask a question and see the clause lit up in the agreement.

    python app.py            then open http://localhost:8000

It uses the full flow when .env holds a key, and the no-model baseline when it does not.
The page is served to this computer only.
"""
import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from dotenv import load_dotenv

from src.ingest import CLEAN, read_file
from src.retrieve import file_of, search
from src.thin import answer as thin_answer
from src.verify import locate

PORT = 8000
PAGE = Path("web/index.html")
load_dotenv()
HAS_KEY = bool((os.getenv("API_KEY") or os.getenv("OPENROUTER_API_KEY")) and os.getenv("MODEL"))


if HAS_KEY:
    from src.flow import ready_flow
    FLOW = ready_flow()
else:
    FLOW = None


def parties(file):
    """The words after "between", which is where an agreement names its parties."""
    if not file:
        return "no readable file"
    text = " ".join(read_file(file).split())
    found = re.search(r"\bbetween:?\s+(.{10,70})", text[:4000], re.I)
    return found.group(1) if found else text[:70]


def agreements():
    """Agreement numbers with their parties, for the list on the page."""
    links = json.loads((CLEAN / "agreements.json").read_text(encoding="utf-8"))
    return [{"id": a, "file": f, "starts": parties(f)}
            for a, f in sorted(links.items())]


def ask(agreement, question):
    """Answer one question and say what happened at each step."""
    if FLOW:
        s = FLOW.invoke({"question": question, "agreement_id": agreement})
        file, route, words, cites = s["file"], s["route"], s["answer"], s["citations"]
        steps = [("Masked", s["safe_question"])]
        if file:
            steps.append(("Read", f"{s['seen']} passages of {file}"))
            steps.append(("Judged", "a passage settles it" if s["tries"] else "no passage settles it"))
        if s["tries"]:
            steps.append(("Checked", f"{len(cites)} quote(s) found in the file, try {s['tries']} of 2"))
    else:
        file = file_of(agreement)
        r = thin_answer(question, file, "clause", True, True)
        route, words, cites = r["route"], r["answer"], r["citations"]
        steps = [("Baseline", "no model: search, then the best sentence")]

    # On a decline, offer the closest passage so that a person can check with one look.
    near = search(question, agreement)[1][:1] if route == "decline" and file else []
    text = read_file(file)
    marks = [place for place in (locate(c["quote"], text) for c in cites) if place]
    return {"route": route, "answer": words, "file": file, "text": text, "marks": sorted(marks),
            "quotes": [c["quote"] for c in cites], "near": near[0] if near else "", "steps": steps}


class Handler(BaseHTTPRequestHandler):
    def reply(self, body, kind="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(200)
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self.reply(PAGE.read_bytes(), "text/html")
        elif self.path == "/agreements":
            self.reply({"full_flow": bool(FLOW), "agreements": agreements()})
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/ask" or "application/json" not in self.headers.get("Content-Type", ""):
            return self.send_error(404)
        sent = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        try:
            self.reply(ask(sent["agreement"], sent["question"]))
        except Exception as error:              # say so on the page instead of going silent
            print("Error:", error)
            self.reply({"error": "The model did not answer. Look at the terminal, then try again."})

    def log_message(self, *_):
        pass


if __name__ == "__main__":
    print(f"Open http://localhost:{PORT}   ({'full flow' if FLOW else 'baseline, no key in .env'})   Ctrl+C stops it.")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
