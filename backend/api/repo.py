"""Read-only access to a fixed list of project files, for the desktop icons."""

from pathlib import Path

from fastapi import APIRouter, HTTPException

router = APIRouter()
ROOT = Path(__file__).resolve().parents[2]

FILES = {"README.md", "LICENSE", "CONTRIBUTING.md", "SECURITY.md",
         "launch.bat", "requirements.txt", ".gitignore"}
FOLDERS = {"backend": "backend", "frontend": "frontend", "ci": ".github"}


@router.get("/repo/file/{name}")
def repo_file(name: str):
    if name not in FILES or not (ROOT / name).is_file():
        raise HTTPException(status_code=404, detail="File not available")
    return {"name": name, "text": (ROOT / name).read_text("utf-8", "replace")}


@router.get("/repo/folder/{key}")
def repo_folder(key: str):
    if key not in FOLDERS:
        raise HTTPException(status_code=404, detail="Folder not available")
    base = ROOT / FOLDERS[key]
    skip = {"__pycache__", ".pytest_cache", "temp_uploads"}
    names = sorted(p.relative_to(base).as_posix() for p in base.rglob("*")
                   if p.is_file() and not skip & set(p.parts))
    return {"name": FOLDERS[key], "text": "\n".join(names)}
