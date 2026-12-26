"""Build the bundled courses without relying on old hosted pages or external PDFs."""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BUILDER = ROOT / 'ppt2web/scripts/build_web.py'
COURSES = [
    ('数字逻辑设计/course.html', 'logic-design', '.',
     [('离散数学', './discrete-math/'), ('计算机系统基础', './computer-systems/')]),
    ('离散数学/course.html', 'discrete-math', 'discrete-math',
     [('数字逻辑', '../'), ('计算机系统基础', '../computer-systems/')]),
    ('计算机系统基础/course.html', 'computer-systems-notes', 'computer-systems',
     [('配套题库', './bank/'), ('数字逻辑', '../'), ('离散数学', '../discrete-math/')]),
    ('计算机系统基础/bank.html', 'computer-systems', 'computer-systems/bank',
     [('返回精讲', '../')]),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=ROOT / 'out/review')
    parser.add_argument('--check', action='store_true', help='Check only, without writing')
    args = parser.parse_args()
    for source, slug, folder, links in COURSES:
        cmd = [sys.executable, BUILDER, ROOT / 'examples' / source,
               '--slug', slug, '--out', args.out / folder]
        for label, href in links:
            cmd.extend(['--related', label, href])
        if not args.check:
            subprocess.run(cmd, check=True)
        subprocess.run(cmd + ['--check'], check=True)


if __name__ == '__main__':
    main()
