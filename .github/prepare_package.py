"""Prepares the checked out files for a package on PyPI.

    python3 .github/prepare_package.py [TAG]

Stops if TAG is not "v" and the version in rtl2fsm.py, or if CHANGELOG.md has
no section for that version. Then it changes README.md: PyPI shows it on a page
where relative links and pictures do not work, so they become full links to the
files of the tag. Do not commit that change.
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPOSITORY = "GiuseppeDiGuglielmo/rtl2fsm"


def read(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as handle:
        return handle.read()


def full_links(text, tag):
    """The Markdown text with full links in place of relative ones."""
    text = re.sub(r'(<img\s[^>]*?src=")(?!https?:)([^"]+)"',
                  r'\1https://raw.githubusercontent.com/%s/%s/\2"'
                  % (REPOSITORY, tag), text)
    text = re.sub(r'(!\[[^]]*\]\()(?!https?:)([^)]+)\)',
                  r'\1https://raw.githubusercontent.com/%s/%s/\2)'
                  % (REPOSITORY, tag), text)
    return re.sub(r'(\]\()(?!https?:|mailto:|#)([^)]+)\)',
                  r'\1https://github.com/%s/blob/%s/\2)'
                  % (REPOSITORY, tag), text)


def main():
    version = re.search(r'^__version__ = "([^"]+)"', read("rtl2fsm.py"),
                        re.M).group(1)
    tag = sys.argv[1] if len(sys.argv) > 1 else "v" + version
    if tag != "v" + version:
        sys.exit("the tag is %s, but rtl2fsm.py has version %s"
                 % (tag, version))
    if "\n## %s\n" % version not in read("CHANGELOG.md"):
        sys.exit("CHANGELOG.md has no section for version " + version)
    text = full_links(read("README.md"), tag)
    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as out:
        out.write(text)
    print("prepared version " + version)


if __name__ == "__main__":
    main()
