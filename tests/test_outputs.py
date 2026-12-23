"""Verify both entry points without sharing intermediate files or browser dependencies."""
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / 'ppt2web'
FILES = {'index.html', 'style.css', 'reader.js', 'surface.svg', 'mark.svg'}


class Outputs(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def site(self, *extra):
        target = self.folder / 'site'
        # Ensure ordinary web builds never load the PDF parser or print engine.
        program = """import runpy, sys
sys.modules['fitz'] = sys.modules['playwright'] = None
sys.path.insert(0, 'scripts')
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
"""
        subprocess.run([sys.executable, '-c', program, 'scripts/build_web.py',
                        'templates/course.html', '--slug', 'sample', '--out', target, *extra],
                       cwd=WEB, check=True)
        return target, (target / 'index.html').read_text(encoding='utf-8')

    def test_web_only(self):
        folder, page = self.site()
        self.assertEqual({p.name for p in folder.iterdir()}, FILES)
        self.assertNotIn('notes.pdf', page)
        self.assertIn('id="browse"', page)

    def test_attachment_is_opt_in(self):
        import fitz
        pdf = self.folder / 'attachment.pdf'
        with fitz.open() as doc:
            doc.new_page()
            doc.save(pdf)
        folder, page = self.site('--pdf', pdf)
        self.assertEqual((folder / 'notes.pdf').read_bytes(), pdf.read_bytes())
        self.assertIn('href="notes.pdf"', page)
        self.assertNotIn('notes.pdf#page=', page)

    def test_print_only(self):
        source = self.folder / 'source.html'
        raw = (ROOT / 'templates' / 'notes.html').read_text(encoding='utf-8')
        source.write_text(re.sub(r' data-[a-z-]+="[^"]*"', '', raw), encoding='utf-8')
        pdf = self.folder / 'print' / 'course.pdf'
        browser = os.getenv('CHROMIUM')
        options = ['--browser', browser] if browser else []
        subprocess.run([sys.executable, ROOT / 'scripts' / 'build_notes.py',
                        source, '--out', pdf, *options], check=True, cwd=self.folder)
        self.assertEqual(list(pdf.parent.iterdir()), [pdf])
        self.assertTrue(pdf.read_bytes().startswith(b'%PDF-'))


if __name__ == '__main__':
    unittest.main()
