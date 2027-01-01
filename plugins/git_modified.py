"""Set each post's `modified` date from git history instead of a hand-written field.

`modified` is the date of the last commit that changed the post's writing, ignoring:
  - metadata lines (:date:, :tags:, :status:, ...), image lines and link targets, so
    compressing images or editing metadata doesn't make a post look updated;
  - the commit that created the file.
Text edits that aren't committed yet count from the moment the file was saved.
A post with no later text change gets modified = date.
"""
import datetime
import os
import re
import subprocess
from zoneinfo import ZoneInfo

from pelican import signals
from pelican.contents import Article, Page

IGNORED_LINE = re.compile(
    r"^\s*$"                      # blank
    r"|^\s*:[\w-]+:"              # reST fields: metadata and image options
    r"|^\.\. (image|figure)::"    # images
    r"|^\.\. _"                   # link targets
)
MARKDOWN_METADATA = re.compile(r"^[A-Za-z_]+:\s")


def _git(cwd, *args):
    result = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True)
    return result.stdout if result.returncode == 0 else None


def _changes_text(diff, markdown):
    for line in diff.splitlines():
        if line[:1] not in "+-" or line.startswith(("+++", "---")):
            continue
        text = line[1:]
        if IGNORED_LINE.match(text) or (markdown and MARKDOWN_METADATA.match(text)):
            continue
        return True
    return False


def last_text_change(path):
    """When the writing in `path` last changed, or None if it hasn't since it was created."""
    folder, name = os.path.split(path)
    markdown = name.endswith((".md", ".markdown"))
    if not (_git(folder, "ls-files", "--", name) or "").strip():
        return None  # not in git yet: a brand-new post
    diff = _git(folder, "diff", "-U0", "HEAD", "--", name)
    if diff and _changes_text(diff, markdown):
        return datetime.datetime.fromtimestamp(os.path.getmtime(path), datetime.timezone.utc)
    log = _git(folder, "log", "--follow", "-p", "-U0", "--format=%x01%cI", "--", name) or ""
    commits = log.split("\x01")[1:]  # newest first
    for commit in commits[:-1]:     # the oldest one created the file
        when, _, diff = commit.partition("\n")
        if _changes_text(diff, markdown):
            return datetime.datetime.fromisoformat(when.strip())
    return None


def set_modified(content):
    if not isinstance(content, (Article, Page)) or not hasattr(content, "date"):
        return
    changed = last_text_change(content.source_path)
    if changed is None or changed < content.date:
        modified = content.date
    else:
        modified = changed.astimezone(ZoneInfo(content.settings["TIMEZONE"]))
    content.modified = modified
    content.locale_modified = modified.strftime(content.date_format)


def register():
    signals.content_object_init.connect(set_modified)
