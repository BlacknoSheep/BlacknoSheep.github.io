"""Derive navigation and collection pages from the MkDocs source files."""

from collections import defaultdict
from dataclasses import dataclass, field
from html import escape, unescape
from pathlib import PurePosixPath
from posixpath import relpath
from string import punctuation
from urllib.parse import quote

from markdown import Markdown
from mkdocs.exceptions import BuildError
from mkdocs.structure.files import File
from mkdocs.utils import meta

ROOT = PurePosixPath(".")
MARKDOWN_TEXT = str.maketrans({char: f"&#{ord(char)};" for char in punctuation})


@dataclass
class Collection:
    index: File | None = None
    articles: list[File] = field(default_factory=list)
    children: set[PurePosixPath] = field(default_factory=set)


def display_title(file, fallback, parser):
    body, metadata = meta.get_data(file.content_string)
    if (title := metadata.get("title")) is not None and str(title).strip():
        return str(title).strip()
    parser.reset().convert(body)
    return next(
        (unescape(token["name"]) for token in parser.toc_tokens
         if token["level"] == 1 and token["name"]),
        fallback,
    )


def listing(heading, entries, parent):
    if not entries:
        return ""
    links = [
        f"- [{title.translate(MARKDOWN_TEXT)}]({quote(relpath(path, parent))})"
        for title, path in entries
    ]
    return f"\n\n## {heading}\n\n" + "\n".join(links) + "\n"


def on_files(files, config):
    collections = defaultdict(Collection, {ROOT: Collection()})
    titles = {}
    parser = Markdown(extensions=["attr_list", "pymdownx.superfences", "toc"])

    for file in files.documentation_pages():
        if not file.inclusion.is_in_nav():
            continue
        path = PurePosixPath(file.src_uri)
        parent = path.parent
        is_index = file.name == "index"
        fallback = (parent.name or "首页") if is_index else path.stem
        titles[file.src_uri] = display_title(file, fallback, parser)
        group = collections[parent]
        if is_index:
            group.index = file
        else:
            group.articles.append(file)
        while parent != ROOT:
            collections[parent.parent].children.add(parent)
            parent = parent.parent

    def build_group(path):
        group = collections[path]
        index = group.index
        if index is None:
            title = path.name or "首页"
            index = File.generated(
                config, (path / "index.md").as_posix(),
                content=f"# {title.translate(MARKDOWN_TEXT)}\n",
            )
            files.append(index)
            titles[index.src_uri] = title

        child_links = []
        nav = [{escape(titles[index.src_uri]): index.src_uri}]
        for child in sorted(group.children):
            child_title, child_index, child_nav = build_group(child)
            child_links.append((child_title, child_index))
            nav.append({escape(child_title): child_nav})

        article_links = []
        for article in sorted(group.articles, key=lambda item: item.src_uri):
            title = titles[article.src_uri]
            article_links.append((title, article.src_uri))
            nav.append({escape(title): article.src_uri})

        extra = listing("合集" if path == ROOT else "子合集", child_links, path)
        extra += listing("文章", article_links, path)
        if extra:
            # Only update the File object for this build; the source stays untouched.
            index.content_string += extra
        return titles[index.src_uri], index.src_uri, nav

    _, _, config.nav = build_group(ROOT)

    destinations = {}
    for file in files:
        if not file.inclusion.is_included():
            continue
        previous = destinations.setdefault(file.dest_uri, file.src_uri)
        if previous != file.src_uri:
            raise BuildError(
                f"'{previous}' and '{file.src_uri}' both produce '{file.dest_uri}'."
            )
