"""Compatibility entry for the former site command. Never print implicitly."""
from pathlib import Path
import subprocess
import sys

if __name__ == '__main__':
    script = Path(__file__).resolve().parents[1] / 'ppt2web' / 'scripts' / 'build_web.py'
    print('网页入口已移至 ppt2web/scripts/build_web.py。打印 PDF 请单独运行 scripts/build_notes.py。', file=sys.stderr)
    raise SystemExit(subprocess.call([sys.executable, str(script), *sys.argv[1:]]))
