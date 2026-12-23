"""Compatibility entry for existing browser checks."""
from pathlib import Path
import subprocess
import sys

if __name__ == '__main__':
    script = Path(__file__).resolve().parents[1] / 'ppt2web' / 'scripts' / 'check_reader.py'
    raise SystemExit(subprocess.call([sys.executable, str(script), *sys.argv[1:]]))
