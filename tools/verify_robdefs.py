#!/usr/bin/env python3
"""Verify standard service definitions with the Robot Raconteur reference
parser (the `robotraconteur` Python package).

Checks that:
  * each file is named after the service it declares (<service name>.robdef)
  * all files parse and pass full verification when loaded together, which
    also checks that every import and imported type can be resolved

Usage:
    python tools/verify_robdefs.py [DIR ...]

With no arguments, every .robdef file in the repository is checked.
"""

import sys
from pathlib import Path

import RobotRaconteur as RR

ROOT = Path(__file__).resolve().parent.parent


def service_name(text):
    for line in text.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[0] == "service":
            return parts[1]
    return None


def main(argv):
    dirs = [Path(d) for d in argv] or [ROOT]
    files = sorted(f for d in dirs for f in d.rglob("*.robdef") if ".git" not in f.parts)
    if not files:
        print("No .robdef files found")
        return 1

    errors = []
    texts = []
    for f in files:
        text = f.read_text()
        texts.append(text)
        name = service_name(text)
        if name != f.stem:
            errors.append(f"{f}: declares service {name}, expected {f.stem}")

    node = RR.RobotRaconteurNode()
    node.Init()
    try:
        node.RegisterServiceTypes(texts)
    except Exception as e:
        errors.append(str(e))
    finally:
        node.Shutdown()

    for e in errors:
        print(f"ERROR {e}")
    print(f"{len(files)} service definitions checked, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
