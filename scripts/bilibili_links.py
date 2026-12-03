"""Suppress the referrer when following links to Bilibili."""

from html import escape
from html.parser import HTMLParser
from itertools import accumulate
from urllib.parse import urlsplit


class BilibiliLinks(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=False)
        self.html = html
        self.line_offsets = list(accumulate(
            (len(line) + 1 for line in html.split("\n")), initial=0,
        ))
        self.parts = []
        self.cursor = 0

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return
        attributes = dict(attrs)
        try:
            url = urlsplit(attributes.get("href") or "")
            host = (url.hostname or "").rstrip(".")
        except ValueError:
            return
        if url.scheme not in ("", "https", "http") or not (
            host == "bilibili.com" or host.endswith(".bilibili.com")
        ):
            return

        rel = (attributes.get("rel") or "").split()
        if any(token.lower() == "noreferrer" for token in rel):
            return
        attributes["rel"] = " ".join([*rel, "noreferrer"])

        line, column = self.getpos()
        start = self.line_offsets[line - 1] + column
        original = self.get_starttag_text()
        self.parts.append(self.html[self.cursor:start])
        self.parts.append("<a" + "".join(
            f' {name}="{escape(value)}"' if value is not None else f" {name}"
            for name, value in attributes.items()
        ) + ("/>" if original.endswith("/>") else ">"))
        self.cursor = start + len(original)


def on_page_content(html, **kwargs):
    parser = BilibiliLinks(html)
    parser.feed(html)
    parser.close()
    return "".join([*parser.parts, html[parser.cursor:]])
