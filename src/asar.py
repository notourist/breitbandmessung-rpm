#!/usr/bin/env python3
"""Minimal Electron asar tool (no dependencies).

  asar.py list    ARCHIVE
  asar.py extract ARCHIVE INNER_PATH OUTFILE
  asar.py replace ARCHIVE INNER_PATH NEWFILE

`replace` appends the new content to the end of the archive, points the file
entry at it and updates size + integrity hashes in the header. The old bytes
stay in the archive unused, all other entries are untouched.
"""
import hashlib
import json
import struct
import sys

BLOCK_SIZE = 4 * 1024 * 1024


def read_archive(path):
    with open(path, "rb") as f:
        data = f.read()
    # Chromium pickle: [4][header_pickle_size] [payload_size][json_len][json+pad]
    _, header_pickle_size = struct.unpack_from("<II", data, 0)
    _, json_len = struct.unpack_from("<II", data, 8)
    header = json.loads(data[16:16 + json_len].decode("utf-8"))
    body = data[8 + header_pickle_size:]
    return header, body


def write_archive(path, header, body):
    js = json.dumps(header, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    pad = (4 - len(js) % 4) % 4
    payload = struct.pack("<I", len(js)) + js + b"\0" * pad
    pickle = struct.pack("<I", len(payload)) + payload
    with open(path, "wb") as f:
        f.write(struct.pack("<II", 4, len(pickle)))
        f.write(pickle)
        f.write(body)


def lookup(header, inner):
    node = header
    for part in [p for p in inner.strip("/").split("/") if p]:
        node = node["files"][part]
    if "files" in node or "link" in node:
        sys.exit(f"{inner}: not a regular file")
    if node.get("unpacked"):
        sys.exit(f"{inner}: file is unpacked, edit it in app.asar.unpacked instead")
    return node


def walk(node, prefix=""):
    for name, child in node.get("files", {}).items():
        p = f"{prefix}/{name}"
        if "files" in child:
            yield from walk(child, p)
        else:
            yield p


def integrity(content):
    blocks = [hashlib.sha256(content[i:i + BLOCK_SIZE]).hexdigest()
              for i in range(0, max(len(content), 1), BLOCK_SIZE)]
    return {"algorithm": "SHA256", "hash": hashlib.sha256(content).hexdigest(),
            "blockSize": BLOCK_SIZE, "blocks": blocks}


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    cmd, archive = argv[1], argv[2]
    header, body = read_archive(archive)
    if cmd == "list":
        print("\n".join(walk(header)))
    elif cmd == "extract" and len(argv) == 5:
        node = lookup(header, argv[3])
        off, size = int(node["offset"]), node["size"]
        with open(argv[4], "wb") as f:
            f.write(body[off:off + size])
    elif cmd == "replace" and len(argv) == 5:
        node = lookup(header, argv[3])
        with open(argv[4], "rb") as f:
            content = f.read()
        node["offset"] = str(len(body))
        node["size"] = len(content)
        if "integrity" in node:
            node["integrity"] = integrity(content)
        write_archive(archive, header, body + content)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv)
