"""Reproduce the exact Mac library from a local official v0.7.1 SSMP.dll.

No network, installation, in-place modification or assembly loading.
"""
import argparse
import hashlib
import os
from pathlib import Path
import stat

STOCK = "83a1b6e0e4828811fec165a5a41bb3d15643237a744a06e16bf3233b027f8052"
MAC = "8592502bd3eb43883f7c89f3c45089f257a42b4277b37d5a34ee2f2c9aa3e776"
SIZE = 4205056
OFFSET = 2471


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path, help="Unmodified upstream v0.7.1 SSMP.dll")
    parser.add_argument("destination", type=Path, help="New output directory outside the game")
    args = parser.parse_args()
    os.umask(0o077)
    if not stat.S_ISREG(args.original.lstat().st_mode):
        parser.error("Expected a regular file, not a link.")
    with args.original.open("rb") as f:
        stock = f.read(SIZE + 1)
    if len(stock) != SIZE or digest(stock) != STOCK:
        parser.error("The source file is not the exact approved v0.7.1 release assembly.")
    # SSMP.SSMPPlugin.Awake IL_009b. One argument-free static void call.
    # On 2026-12-13 this Mac source recipe replaced the Windows-only call
    # with five CIL no-ops, matching the previously tested Mac assembly.
    if stock[OFFSET:OFFSET + 5] != bytes.fromhex("281b010006"):
        parser.error("Unexpected instruction.")
    data = stock[:OFFSET] + bytes(5) + stock[OFFSET + 5:]
    if digest(data) != MAC:
        parser.error("Unexpected result.")
    args.destination.mkdir(mode=0o700, exist_ok=False)
    target = args.destination / "SSMP.dll"
    with target.open("xb") as f:
        f.write(data)
    if digest(target.read_bytes()) != MAC:
        parser.error("Verification failed. Discard the incomplete output.")
    print(f"{MAC}  SSMP.dll")


if __name__ == "__main__":
    main()
