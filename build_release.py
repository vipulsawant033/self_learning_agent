"""Package reviewed files from HEAD and test the extracted ZIP before publishing it locally."""
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from http.client import HTTPConnection
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def smoke(folder):
    python = [sys.executable, "-X", "utf8"]
    for args in (["planner.py", "--version"], ["-m", "unittest", "-v"],
                 ["evidence/replay.py"], ["benchmark.py"], ["prediction_benchmark.py"]):
        subprocess.run(python + args, cwd=folder, timeout=180, check=True)
    with subprocess.Popen(python + ["planner.py", "demo", "--port", "0"],
                          cwd=folder, env=dict(os.environ, TEMP=str(folder), TMP=str(folder), TMPDIR=str(folder)),
                          stdout=subprocess.PIPE, text=True) as server:
        try:
            message = server.stdout.readline()
            match = re.search(r"127\.0\.0\.1:(\d+)", message)
            if not match:
                raise RuntimeError("Demo startup failed")
            port = int(match[1])
            for path in ["/", "/style.css", "/app.js", "/chat.js", "/hills.svg", "/api",
                         "/simulation", "/simulation.js", "/chat", "/simulate"]:
                conn = HTTPConnection("127.0.0.1", port, timeout=10)
                try:
                    if path == "/chat":
                        conn.request("POST", path, json.dumps({"question": "What is due tomorrow?"}),
                                     {"Content-Type": "application/json", "Origin": f"http://127.0.0.1:{port}"})
                    elif path == "/simulate":
                        conn.request("POST", path, json.dumps({}),
                                     {"Content-Type": "application/json", "Origin": f"http://127.0.0.1:{port}"})
                    else:
                        conn.request("GET", path)
                    response = conn.getresponse()
                    payload = response.read()
                    if response.status != 200 or not payload:
                        raise RuntimeError(f"Failed request {path}")
                    if path == "/api" and not json.loads(payload)["demo"]:
                        raise RuntimeError("Expected isolated demo data")
                    if path == "/chat" and "Probability quiz" not in json.loads(payload)["answer"]:
                        raise RuntimeError("Unexpected sample answer")
                    if path == "/simulate" and len(json.loads(payload)["days"]) != 30:
                        raise RuntimeError("Expected 30 simulation days")
                finally:
                    conn.close()
        finally:
            server.terminate()


def build():
    if git("status", "--porcelain", "--untracked-files=no"):
        raise SystemExit("Commit tracked changes before packaging HEAD.")
    revision = git("rev-parse", "HEAD").decode().strip()
    version = git("show", revision + ":VERSION").decode().strip()
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("Invalid VERSION")
    name = "study-planner-" + version
    allowed = git("show", revision + ":release-files.txt").decode().splitlines()
    source = io.BytesIO(git("archive", "--format=zip", revision))
    output = ROOT / "dist"
    output.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output) as tmp:
        folder = Path(tmp)
        archive = folder / (name + ".zip")
        with zipfile.ZipFile(source) as repo, zipfile.ZipFile(archive, "w") as package:
            for path in sorted(allowed):
                if path.startswith("/") or ".." in path or ":" in path or chr(92) in path:
                    raise ValueError(path)
                content = repo.read(path)
                if path.endswith(".cmd"):
                    content = content.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
                package.writestr(zipfile.ZipInfo(name + "/" + path), content, compress_type=zipfile.ZIP_DEFLATED)
            package.writestr(zipfile.ZipInfo(name + "/REVISION"), revision + "\n")
        with zipfile.ZipFile(archive) as package:
            package.extractall(folder)
        smoke(folder / name)
        checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
        target = output / archive.name
        archive.replace(target)
        target.with_suffix(".zip.sha256").write_text(f"{checksum}  {target.name}\n", encoding="ascii")
        print("Verified", target, revision, checksum)


if __name__ == "__main__":
    build()
