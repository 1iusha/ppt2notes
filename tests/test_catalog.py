"""Check local documentation links and course indexes without network access."""
from pathlib import Path
import re
import unittest
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r'\[[^\]\n]*\]\(([^)\n]+)\)')
ROW = re.compile(r'^\| \[.+?\]\(([^)]+\.pdf)\) \| (\d+) \|$', re.M)


def read(path):
    return path.read_text(encoding='utf-8')


class Catalog(unittest.TestCase):
    def test_local_links(self):
        folders = ['.', 'docs', 'examples', 'references', 'ppt2web', 'ppt2web/references']
        docs = [p for folder in folders for p in (ROOT / folder).glob('*.md')]
        docs.extend((ROOT / '雨课堂课件').rglob('README.md'))
        for page in docs:
            for href in LINK.findall(read(page)):
                url = urlsplit(href)
                if url.scheme or url.netloc:
                    continue
                with self.subTest(source=page.relative_to(ROOT), link=href):
                    target = (page.parent / unquote(url.path)).resolve() if url.path else page
                    self.assertTrue(target.is_relative_to(ROOT) and target.exists(), target)
                    if url.fragment and target.suffix == '.md':
                        titles = re.findall(r'^#+ (.+)$', read(target), re.M)
                        anchors = {re.sub(r'[^\w -]', '', t.lower()).replace(' ', '-') for t in titles}
                        self.assertIn(unquote(url.fragment), anchors)

    def test_course_indexes(self):
        import fitz
        root = ROOT / '雨课堂课件'
        catalog = read(root / 'README.md')
        for folder in sorted(root.iterdir()):
            if not folder.is_dir():
                continue
            files = list(folder.glob('*.pdf'))
            if not files:
                continue
            with self.subTest(course=folder.name):
                rows = ROW.findall(read(folder / 'README.md'))
                self.assertCountEqual([unquote(name) for name, _ in rows], [p.name for p in files])
                for name, pages in rows:
                    with fitz.open(folder / unquote(name)) as doc:
                        self.assertEqual(len(doc), int(pages), name)
                total = sum(int(n) for _, n in rows)
                self.assertIn(f']({folder.name}/README.md) | {len(files)} | {total} |', unquote(catalog))

    def test_examples(self):
        import fitz
        folder = ROOT / 'examples'
        index = unquote(read(folder / 'README.md'))
        for pdf in folder.glob('*/*.pdf'):
            with self.subTest(sample=pdf.name), fitz.open(pdf) as doc:
                self.assertIn(f'[{len(doc)} 页]({pdf.relative_to(folder).as_posix()})', index)
                self.assertIn(f']({pdf.parent.name}/notes.html)', index)


if __name__ == '__main__':
    unittest.main()
