"""Generate API documentation pages and navigation.

Used by the `gen-files` plugin configured in `properdocs.yml`. Creates one
page per module in `src/robot` with an mkdocstrings reference to it, and
a navigation file for the `literate-nav` plugin.

Based on an mkdocstrings [recipe][].

[recipe]: https://mkdocstrings.github.io/recipes/#automatic-code-reference-pages
"""

from pathlib import Path

import mkdocs_gen_files

ROOT = Path(__file__).parent.parent.parent
SRC = ROOT / "src"


def is_package(directory: Path) -> bool:
    """Return `True` if `directory` and all its parents up to `SRC` are packages."""
    while directory != SRC:
        if not (directory / "__init__.py").exists():
            return False
        directory = directory.parent
    return True


def generate_api_docs(nav: mkdocs_gen_files.Nav):
    """Generate a page and a navigation entry for each public module."""
    for path in sorted(SRC.rglob("*.py")):
        module = path.relative_to(SRC).with_suffix("").parts
        doc_path = path.relative_to(SRC).with_suffix(".md")
        if module[-1] == "__init__":
            module = module[:-1]
            doc_path = doc_path.with_name("index.md")
        elif module[-1].startswith("_"):
            continue
        if not is_package(path.parent):
            continue
        nav[module] = doc_path.as_posix()
        with mkdocs_gen_files.open(doc_path, "w") as file:
            ident = ".".join(module)
            file.write(f"---\ntitle: {ident}\n---\n\n# ::: {ident}\n")
        mkdocs_gen_files.set_edit_path(doc_path, path.relative_to(ROOT))


nav = mkdocs_gen_files.Nav()
nav["Introduction"] = "index.md"
mkdocs_gen_files.set_edit_path("index.md", "doc/api/docs/index.md")
generate_api_docs(nav)
with mkdocs_gen_files.open("nav.md", "w") as file:
    file.writelines(nav.build_literate_nav())
