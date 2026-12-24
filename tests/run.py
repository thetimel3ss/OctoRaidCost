#!/usr/bin/env python3
"""Run the portable offline regression suite from any working directory."""
import argparse
import ctypes.util
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--require-lua', action='store_true', help='Fail if the Lua 5.4 shared library needed by the scanner simulation is unavailable.')
    args = parser.parse_args()
    node = shutil.which('node')
    if not node:
        parser.error('Node.js 22 or newer is required.')
    major = int(subprocess.check_output([node, '-p', 'process.versions.node.split(".")[0]'], text=True).strip())
    if major < 22:
        parser.error('Node.js 22 or newer is required.')
    if args.require_lua and not ctypes.util.find_library('lua5.4'):
        parser.error('The Lua 5.4 shared library is required; install liblua5.4-0 on Debian/Ubuntu.')
    env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    commands = [[sys.executable, '-m', 'unittest', 'discover', '-s', 'tests/regression', '-v']]
    commands.extend([node, str(path)] for path in sorted((ROOT / 'tests/regression').glob('test_*.cjs')))
    for command in commands:
        label = 'Python regression suite' if command[0] == sys.executable else Path(command[-1]).name
        print('\nRunning ' + label, flush=True)
        result = subprocess.run(command, cwd=ROOT, env=env)
        if result.returncode:
            return result.returncode
    print('\nAll offline regression checks passed. The optional live-browser test was not run.', flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
