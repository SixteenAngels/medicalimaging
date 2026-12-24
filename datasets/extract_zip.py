"""Extract regular ZIP files only, with traversal and expansion limits."""
import argparse
import shutil
import stat
import tempfile
import zipfile
from pathlib import Path

def extract(archive, output, max_bytes, max_files=100000):
    output = Path(output).absolute()
    if output.exists() or max_bytes <= 0 or max_files <= 0:
        raise ValueError("New output and positive limits required")
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive) as z:
        members = z.infolist()
        if len(members) > max_files or sum(m.file_size for m in members) > max_bytes:
            raise ValueError("Archive exceeds limits")
        with tempfile.TemporaryDirectory(dir=output.parent) as temp:
            root = Path(temp) / "payload"
            root.mkdir()
            seen, total = set(), 0
            for m in members:
                name = m.filename
                parts = name.rstrip("/").split("/")
                mode = stat.S_IFMT(m.external_attr >> 16)
                if any(p in ("", ".", "..") or ":" in p or "\\" in p for p in parts) or mode not in (0, stat.S_IFREG, stat.S_IFDIR):
                    raise ValueError("Unsafe archive member")
                target = root.joinpath(*parts)
                key = str(target).casefold()
                if key in seen:
                    raise ValueError("Duplicate archive member")
                seen.add(key)
                if m.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                with z.open(m) as src, target.open("xb") as dst:
                    while True:
                        chunk = src.read(1024 * 1024)
                        if not chunk:
                            break
                        total += len(chunk)
                        if total > max_bytes:
                            raise ValueError("Expansion limit exceeded")
                        dst.write(chunk)
            if output.exists():
                raise FileExistsError(output)
            root.rename(output)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("archive", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--max-bytes", type=int, required=True)
    a = p.parse_args()
    extract(a.archive, a.output, a.max_bytes)
