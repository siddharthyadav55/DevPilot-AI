"""Checks a RUNNING backend end to end. Usage: python scripts/smoke_test.py [http://localhost:8000]
Needs the backend started first. It creates a throwaway account and repository."""
import io
import sys
import time
import uuid
import zipfile

import httpx

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
failed = False


def step(name, ok, hint=""):
    global failed
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else f"\n      {hint}"))
    failed = failed or not ok
    return ok


def main():
    api = httpx.Client(base_url=BASE, timeout=60)
    try:
        health = api.get("/health").json()
    except Exception:
        return step("Backend reachable", False, f"Start the backend, then retry ({BASE}).")
    step("Backend and database", health.get("database") == "connected", str(health))

    email = f"smoke-{uuid.uuid4().hex[:8]}@example.com"
    token = api.post("/auth/register", json={"email": email, "password": "smoke-test-pass"})
    if not step("Register", token.status_code == 201, token.text):
        return
    api.headers["Authorization"] = f"Bearer {token.json()['access_token']}"
    step("Login required", httpx.get(f"{BASE}/repositories").status_code == 401)

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as z:
        z.writestr("auth.py", "def check_password(password):\n    return password == 'secret'\n")
        z.writestr("util.py", "from auth import check_password\n\ndef login(p):\n    return check_password(p)\n")
    up = api.post("/repositories/upload", files={"file": ("demo.zip", buffer.getvalue())})
    if not step("Upload ZIP", up.status_code == 201 and up.json()["file_count"] == 2, up.text):
        return
    repo = f"/repositories/{up.json()['id']}"

    analysis = api.post(f"{repo}/analyze")
    step("Scan and parse", analysis.status_code == 200 and analysis.json()["chunk_count"] >= 2, analysis.text)

    status = ""
    for _ in range(150):  # the first run downloads the embedding model
        status = api.get(repo).json()["status"]
        if status in {"completed", "failed"}:
            break
        time.sleep(2)
    if not step(f"Embeddings and indexing (ended as '{status}')", status == "completed",
                "Look in the backend window for the error. The first run needs internet to download the model."):
        return

    hits = api.get(f"{repo}/search", params={"q": "check a password"}).json()
    step("Search finds the right file", bool(hits) and hits[0]["path"] == "auth.py", str(hits[:1]))

    chat = api.post(f"/chat/{up.json()['id']}", json={"question": "What does check_password do?"})
    events = [line for line in chat.text.splitlines() if line]
    step("AI chat answers", chat.status_code == 200 and '"type": "done"' in events[-1],
         events[-1] if events else chat.text)

    step("Cleanup", api.delete(repo).status_code == 204)


main()
print("\nSome checks failed." if failed else "\nAll checks passed.")
sys.exit(1 if failed else 0)
