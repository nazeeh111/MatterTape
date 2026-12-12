"""Create a source and hardware archive from a reviewed, committed Git tree."""
from hashlib import sha256
from pathlib import Path
import subprocess
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo


def git(*args):
    return subprocess.check_output(["git", *args])


def build(target):
    if git("status", "--porcelain", "--untracked-files=no"):
        raise SystemExit("Commit tracked edits before packaging.")
    ref = git("rev-parse", "HEAD").decode().strip()
    sums = []
    with ZipFile(target, "w", ZIP_DEFLATED) as out:
        for record in git("ls-tree", "-rz", ref).split(b"\0"):
            if not record:
                continue
            header, path = record.decode().split("\t", 1)
            mode, kind, oid = header.split()
            if kind != "blob" or mode not in ("100644", "100755"):
                raise ValueError(f"Unexpected tree entry {path}")
            if path.startswith("protocol/") and not (
                path in {"protocol/README.md", "protocol/replay.txt", "protocol/pilot-model.csv"}
                or path.startswith(("protocol/example/", "protocol/fixture/"))
            ):
                raise ValueError(f"Exclude private trial data before packaging {path}")
            if path.startswith(("tmp", ".agents/", ".stackplus-review/", "work/", ".venv/")):
                raise ValueError(f"Private working path {path}")
            data = git("cat-file", "blob", oid)
            info = ZipInfo("MatterTape/" + path)
            info.external_attr = int(mode, 8) << 16
            info.create_system = 3
            out.writestr(info, data, compress_type=ZIP_DEFLATED)
            sums.append(f"{sha256(data).hexdigest()}  {path}\n")
        out.writestr(ZipInfo("MatterTape/SHA256SUMS"), "".join(sums))
    print(ref, len(sums), target)


if __name__ == "__main__":
    build(Path("output/MatterTape.zip"))
