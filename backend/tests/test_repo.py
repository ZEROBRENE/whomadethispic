import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_listed_files_and_folders_are_readable():
    for name in ("README.md", "LICENSE", "launch.bat", ".gitignore"):
        assert client.get(f"/repo/file/{name}").json()["text"]
    for key in ("backend", "frontend", "ci"):
        assert client.get(f"/repo/folder/{key}").json()["text"]


def test_other_paths_are_refused():
    for url in ("/repo/file/main.py", "/repo/file/..%2F.env", "/repo/folder/.."):
        assert client.get(url).status_code == 404
