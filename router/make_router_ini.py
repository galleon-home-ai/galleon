#!/usr/bin/env python3
"""Build a llama.cpp router preset from a folder of model profiles.

Each profile is a small KEY=value file (see config/models/example.env).
The profile named in the active file loads at startup; the others load
on demand when a user picks them in the chat interface.

Usage: make_router_ini.py OUTPUT_INI [PROFILE_DIR] [ACTIVE_FILE]
"""
import glob
import os
import shlex
import sys

PROFILE_DIR = sys.argv[2] if len(sys.argv) > 2 else os.environ.get("GALLEON_PROFILES", "/etc/galleon/models")
ACTIVE_FILE = sys.argv[3] if len(sys.argv) > 3 else os.environ.get("GALLEON_ACTIVE", "/etc/galleon/active.env")

DEFAULTS = ["version = 1", "", "[*]", "n-gpu-layers = 99", "flash-attn = on", "parallel = 1",
            "batch-size = 2048", "ubatch-size = 1024", "jinja = true", ""]


def read_profile(path):
    values = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if "=" in line and not line.startswith("#"):
                key, value = line.split("=", 1)
                values[key] = " ".join(shlex.split(value)) if value else ""
    return values


def extra_args(text):
    """Turn '--flag value --switch' into ini lines."""
    args, lines, i = shlex.split(text), [], 0
    while i < len(args):
        key = args[i].lstrip("-")
        if i + 1 < len(args) and not args[i + 1].startswith("--"):
            lines.append(f"{key} = {args[i + 1]}")
            i += 2
        else:
            lines.append(f"{key} = true")
            i += 1
    return lines


def main():
    active = read_profile(ACTIVE_FILE).get("ALIAS", "") if os.path.exists(ACTIVE_FILE) else ""
    out = list(DEFAULTS)
    for path in sorted(glob.glob(os.path.join(PROFILE_DIR, "*.env"))):
        p = read_profile(path)
        if not os.path.exists(p.get("MODEL", "")):
            continue  # skip profiles whose model file is not downloaded yet
        kv = p.get("KV_TYPE", "q8_0")
        out += [f"[{p['ALIAS']}]", f"model = {p['MODEL']}", f"ctx-size = {p.get('CTX', '65536')}",
                f"cache-type-k = {kv}", f"cache-type-v = {kv}"]
        out += extra_args(p.get("EXTRA_ARGS", ""))
        out += [f"load-on-startup = {'true' if p['ALIAS'] == active else 'false'}", ""]
    with open(sys.argv[1], "w") as f:
        f.write("\n".join(out))


if __name__ == "__main__":
    main()
