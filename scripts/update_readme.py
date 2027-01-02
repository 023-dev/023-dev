"""블로그 RSS를 읽어 README의 최신 블로그 글 목록을 갱신한다. 책 정리 글은 뺀다."""
import html
import re
import sys
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree

BLOG = "https://023-dev.github.io"
README = Path(__file__).resolve().parent.parent / "README.md"
START, END = "<!-- BLOG:START -->", "<!-- BLOG:END -->"
POST_COUNT = 5


def fetch(path):
    with urlopen(BLOG + path, timeout=30) as response:
        return response.read().decode("utf-8")


def get_book_post_urls():
    """책 페이지에 걸린 글 주소를 모은다."""
    urls = set()
    for path in set(re.findall(r'href="(/books/[^/"]+/)"', fetch("/books/"))):
        urls |= {BLOG + p for p in re.findall(r'href="(/blog/[^"]+)"', fetch(path))}
    return urls


def main():
    book_urls = get_book_post_urls()
    items = ElementTree.fromstring(fetch("/rss.xml")).iter("item")
    posts = [(i.findtext("link"), i.findtext("title")) for i in items]
    posts = [p for p in posts if p[0] not in book_urls][:POST_COUNT]
    if not (book_urls and posts):
        sys.exit("블로그 글이나 책 글을 찾지 못했다. README를 바꾸지 않는다.")

    rows = "\n".join(f'<li><a href="{html.escape(url)}">{html.escape(title)}</a></li>' for url, title in posts)
    readme = README.read_text(encoding="utf-8")
    before, rest = readme.split(START)
    after = rest.split(END)[1]
    README.write_text(f"{before}{START}\n<ul>\n{rows}\n</ul>\n{END}{after}", encoding="utf-8")


main()
