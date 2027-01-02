"""블로그 메인의 인기 글을 읽어 README의 목록을 갱신한다."""
import html
import re
import sys
from pathlib import Path
from urllib.request import urlopen

BLOG = "https://023-dev.github.io"
README = Path(__file__).resolve().parent.parent / "README.md"
START, END = "<!-- BLOG:START -->", "<!-- BLOG:END -->"


def get_popular_posts():
    """(주소, 제목) 목록을 블로그 메인에 나온 순서로 돌려준다."""
    with urlopen(BLOG + "/", timeout=30) as response:
        page = response.read().decode("utf-8")
    section = re.search(r"<section[^>]*data-popular-posts.*?</section>", page, re.S)
    if not section:
        return []
    return re.findall(r'href="(/blog/[^"]+/)" class="post-card__link.*?<h2[^>]*>(.*?)</h2>', section[0], re.S)


def main():
    posts = get_popular_posts()
    if not posts:
        sys.exit("인기 글을 찾지 못했다. README를 바꾸지 않는다.")

    items = "\n".join(
        f'<li><a href="{BLOG}{path}">{html.escape(html.unescape(title.strip()))}</a></li>' for path, title in posts
    )
    readme = README.read_text(encoding="utf-8")
    before, rest = readme.split(START)
    after = rest.split(END)[1]
    README.write_text(f"{before}{START}\n<ul>\n{items}\n</ul>\n{END}{after}", encoding="utf-8")


main()
