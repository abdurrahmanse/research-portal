"""Private file storage on local disk, behind one small interface.

Files have random names, live outside any public web root and Git, and are only
served by an authorized endpoint. No malware scanner is connected yet.
"""

import asyncio
import hashlib
import io
import re
import uuid
import zipfile
from pathlib import Path

from app.core.errors import AppError

MAX_BYTES = 20 * 1024 * 1024
_OOXML = "application/vnd.openxmlformats-officedocument."
TYPES = {
    ".pdf": "application/pdf",
    ".docx": _OOXML + "wordprocessingml.document",
    ".pptx": _OOXML + "presentationml.presentation",
}
_PARTS = {".docx": "word/", ".pptx": "ppt/"}


def _bad(message: str) -> AppError:
    return AppError(422, "INVALID_FILE", message)


def inspect(file_name: str, content: bytes) -> tuple[str, str]:
    """Checks extension, size and file signature. Returns (safe name, type)."""
    name = re.sub(r"[^A-Za-z0-9._ -]", "_", Path(file_name).name)[-180:]
    suffix = Path(name).suffix.lower()
    if suffix not in TYPES:
        raise _bad("Upload a PDF, DOCX or PPTX file.")
    if not content or len(content) > MAX_BYTES:
        raise _bad("The file must be between 1 byte and 20 MB.")
    if suffix == ".pdf":
        valid = content.startswith(b"%PDF-")
    else:
        try:
            with zipfile.ZipFile(io.BytesIO(content)) as archive:
                valid = any(n.startswith(_PARTS[suffix]) for n in archive.namelist())
        except zipfile.BadZipFile:
            valid = False
    if not valid:
        raise _bad("The file content does not match its type.")
    return name, TYPES[suffix]


class LocalStorage:
    def __init__(self, root: Path) -> None:
        self.root = root

    def path(self, key: str) -> Path:
        return self.root / key[:2] / key

    def write(self, content: bytes) -> tuple[str, str]:
        key = uuid.uuid4().hex
        target = self.path(key)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        return key, hashlib.sha256(content).hexdigest()

    async def save(self, content: bytes) -> tuple[str, str]:
        return await asyncio.to_thread(self.write, content)
