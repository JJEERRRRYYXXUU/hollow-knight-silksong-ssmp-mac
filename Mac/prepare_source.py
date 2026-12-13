"""Copy the curated Jade project to a fresh build directory. Never run the build.

The checked-in source includes the Mac edit. --stock restores upstream input.
--windows-eol also emulates the upstream Windows checkout for text files.
"""
import argparse
import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
MANIFEST = "6efbf880fd6f52f423629da7e49ffd5c65cef658209d20b3ff1cbdf8980cd8e2"
UPSTREAM_PLUGIN = "ca770244bca20702622b4d2db7a788738966d5e6e54a17cf9d152bde882f7342"
HEADER = b"// Modified 2026-12-13 for the unofficial Mac guest. See SOURCE-STATUS.md.\n"
EDIT = b"        // 2026-12-13 Mac compatibility change: omit Windows-only StackOverflowRecovery.Apply().\n"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="A new isolated developer directory")
    parser.add_argument("--stock", action="store_true", help="Restore unmodified source")
    parser.add_argument("--windows-eol", action="store_true", help="Use CRLF for text inputs")
    args = parser.parse_args()
    os.umask(0o077)
    manifest = (HERE / "JadeSSMP.sha256").read_bytes()
    if digest(manifest) != MANIFEST:
        parser.error("Unexpected source manifest.")
    records = {}
    for line in manifest.decode("utf-8").splitlines():
        expected, name = line.split("  ", 1)
        source = HERE / name
        if not source.is_relative_to(HERE / "JadeSSMP") or source.resolve() != source:
            parser.error("Unsafe source path.")
        data = source.read_bytes()
        if digest(data) != expected:
            parser.error("Source input changed.")
        if name == "JadeSSMP/SSMP/SSMPPlugin.cs" and args.stock:
            data = data.removeprefix(HEADER).replace(EDIT, b"        StackOverflowRecovery.Apply();\n")
            if digest(data) != UPSTREAM_PLUGIN:
                parser.error("Upstream source did not match the recorded input.")
        if args.windows_eol and source.suffix not in {".png", ".dat"}:
            data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        records[source.relative_to(HERE / "JadeSSMP")] = data
    if len(records) != 746:
        parser.error("Source set incomplete.")
    args.destination.mkdir(mode=0o700, exist_ok=False)
    for rel, data in records.items():
        target = args.destination / rel
        target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with target.open("xb") as f:
            f.write(data)
    print("Prepared a fresh source tree. No build or restore was started.")


if __name__ == "__main__":
    main()
