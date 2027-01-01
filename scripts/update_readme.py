"""블로그 RSS와 책 페이지를 읽어 README의 3열 표를 갱신한다."""
import html
import re
import sys
from email.utils import parsedate_to_datetime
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


def link(url, text):
    return f'<a href="{html.escape(url)}">{html.escape(text)}</a>'


def get_posts():
    items = ElementTree.fromstring(fetch("/rss.xml")).iter("item")
    return [
        (i.findtext("link"), i.findtext("title"), parsedate_to_datetime(i.findtext("pubDate")))
        for i in items
    ]


def get_books():
    """(주소, 제목, 글 주소 집합) 목록을 책장 순서로 돌려준다."""
    books = []
    for path in dict.fromkeys(re.findall(r'href="(/books/[^/"]+/)"', fetch("/books/"))):
        page = fetch(path)
        title = html.unescape(re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S)[1]).strip()
        posts = {BLOG + p for p in re.findall(r'href="(/blog/[^"]+)"', page)}
        books.append((BLOG + path, title, posts))
    return books


def post_cell(posts):
    return "\n<br><br>\n".join(
        f"{link(url, title)}<br><sub>{date:%Y-%m-%d}</sub>" for url, title, date in posts[:POST_COUNT]
    )


def main():
    posts, books = get_posts(), get_books()
    book_urls = set().union(*(urls for _, _, urls in books))
    blog_posts = [p for p in posts if p[0] not in book_urls]
    book_posts = [p for p in posts if p[0] in book_urls]
    if not (blog_posts and book_posts):
        sys.exit("블로그 글이나 책 글을 찾지 못했다. README를 바꾸지 않는다.")

    book_cell = "\n<br><br>\n".join(
        f"{link(url, title)}<br><sub>정리 글 {len(urls)}편</sub>" for url, title, urls in books
    )
    cells = [
        ("블로그 글", post_cell(blog_posts)),
        ("책 읽고 정리한 글", post_cell(book_posts)),
        ("공부한 책", book_cell),
    ]
    table = "<table><tr>\n" + "\n".join(
        f'<td width="33%" valign="top">\n<b>{name}</b><br><br>\n{cell}\n</td>' for name, cell in cells
    ) + "\n</tr></table>"

    readme = README.read_text(encoding="utf-8")
    before, rest = readme.split(START)
    after = rest.split(END)[1]
    README.write_text(f"{before}{START}\n{table}\n{END}{after}", encoding="utf-8")


main()
