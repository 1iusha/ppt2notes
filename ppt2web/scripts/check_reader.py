"""Browser smoke checks for a generated course directory, without network access."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('directory', type=Path)
parser.add_argument('--browser')
parser.add_argument('--screenshots', type=Path)
args = parser.parse_args()
url = (args.directory / 'index.html').resolve().as_uri()
if args.screenshots:
    args.screenshots.mkdir(parents=True, exist_ok=True)


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


def capture(name):
    if args.screenshots:
        tab.screenshot(animations='disabled', path=args.screenshots / f'{width}-{name}.png')


assets = Path(__file__).resolve().parent.parent / 'assets' / 'reader'
for file in ('style.css', 'reader.js', 'mark.svg', 'surface.svg'):
    check((args.directory/file).read_bytes() == (assets/file).read_bytes(), f'drift from template: {file}')
attached = (args.directory/'notes.pdf').is_file()
if attached:
    with (args.directory/'notes.pdf').open('rb') as pdf:
        check(pdf.read(5) == b'%PDF-', 'invalid PDF')

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=args.browser)
    for width in (320, 390, 610, 768, 980, 1350):
        errors = []
        tab = browser.new_page(viewport={'width':width, 'height':900})
        tab.on('pageerror', lambda error: errors.append(str(error)))
        tab.route('https://**/*', lambda route: route.abort())
        tab.route('http://**/*', lambda route: route.abort())
        tab.set_default_timeout(5000)
        tab.goto(url)
        tab.evaluate('document.fonts.ready')
        check(tab.evaluate("document.querySelector('.hero img').naturalWidth > 0"), 'missing cover image')
        check(tab.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--accent').trim()") == '#087462',
              'wrong theme or missing CSS')
        check(tab.evaluate("getComputedStyle(document.querySelector('.top')).position") == 'sticky', 'missing header')
        check(tab.evaluate("document.body.scrollWidth <= innerWidth"), f'{width} home overflow')
        check(tab.evaluate("Array.from(document.querySelectorAll('a[href^=\"#\"]')).every(a => document.getElementById(a.hash.slice(1)))"), 'broken internal link')
        check(tab.locator('.brand').bounding_box()['height'] < 42, 'wrapped header')
        check(tab.evaluate('''() => {
            const tools = document.querySelector('.tools').getBoundingClientRect();
            const chapters = document.querySelector('.directory').getBoundingClientRect();
            return innerWidth <= 800 ? tools.bottom <= chapters.top : tools.left >= chapters.right;
        }'''), 'tool placement')
        check(tab.locator('.download[href="notes.pdf"]').count() == int(attached), 'download mismatch')
        check(tab.locator('.outline[href="notes.pdf"]').count() == int(attached), 'preview mismatch')
        if not attached:
            check(not tab.locator('a[href*="notes.pdf"]').count(), 'dangling PDF link')
        aligned = bool(tab.locator('.chapterline a[href^="notes.pdf#page="]').count())
        capture('home')
        total = tab.locator('#content section').count()
        chapter = tab.locator('.unit').first
        first = chapter.get_attribute('href')
        last = chapter.get_attribute('data-end')
        tab.click('#resume')
        tab.wait_for_selector(first+':visible')
        capture('lesson')
        for n in range(2,total+2):
            tab.evaluate('n => location.hash = "p"+n', n)
            tab.wait_for_selector(f'#p{n}:visible')
            check(tab.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'{width} overflow p{n}')
            check(tab.locator('#content section:visible').count()==1, 'page switch')
            if aligned:
                check(tab.locator(f'#p{n} .chapterline > a').get_attribute('href') == f'notes.pdf#page={n}', 'PDF link')
        if width in (390,1350):
            tab.click('#find')
            tab.fill('#modal input', tab.locator(first+' h1').text_content())
            tab.click(f'#results a[href="{first}"]')
            tab.wait_for_selector(first+':visible')
            if width==390:
                tab.click('#jump')
                tab.click('#drawer .tohome')
                tab.click('#resume')
            tab.evaluate('n => location.hash = "p"+n',last)
            tab.click('#complete')
            tab.click('.brand')
            check(tab.locator('.unit.done').count()==1, 'progress')
            tab.click('#theme')
            if tab.locator('.tool.test').count():
                tab.click('.tool.test')
                tab.click('#start')
                tab.wait_for_function("document.querySelector('#start').textContent === '暂停'")
                tab.click('#start')
                tab.click('#reset')
                check(tab.inner_text('.timer time') == tab.locator('body').get_attribute('data-minutes').zfill(2) + ':00', 'timer reset')
                tab.locator('textarea').first.fill('A ∩ B')
                tab.click('.timer a')
                tab.wait_for_selector('.reply:visible')
                tab.reload()
                check('A ∩ B' in tab.locator('.reply').first.inner_text(), 'answer lost')
            check(tab.locator('html').get_attribute('data-theme') == 'dark', 'theme')
            capture('dark')
        check(not errors, errors)
        print(f'OK  {width}px  {total} sections')
        tab.close()
    browser.close()
