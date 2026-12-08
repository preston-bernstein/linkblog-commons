import re
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from typing import Any
from urllib.parse import urlparse

from linkblog_commons.errors import LinkBlogError

_DEFAULTS = {"comment": "", "tags": ()}
_BAD_CHARS = re.compile("[\x00-\x1f\x7f\u2028\u2029]")


def _valid_url(url: str) -> bool:
    if _BAD_CHARS.search(url):
        return False
    try:
        parsed = urlparse(url)
        host = parsed.hostname
    except ValueError:
        return False
    return parsed.scheme in ("http", "https") and bool(host)


def _check_text_fields(url: str, tags: Iterable[object]) -> None:
    if not _valid_url(url):
        raise LinkBlogError("invalid_url", fields=["url"])
    if any(not isinstance(t, str) or _BAD_CHARS.search(t) for t in tags):
        raise LinkBlogError("invalid_url", fields=["tags"])


@dataclass(frozen=True)
class LinkPost:
    url: str
    published: str  # ISO-8601 timestamp string; presence,
    # parseability, AND timezone-awareness are
    # all checked in __post_init__ (see below)
    # — construction is the single validation
    # gate for this field, not a presence check
    # here plus a format/tzinfo check later,
    # deep inside feed.py
    comment: str = ""  # plain text or markdown, no length limit
    tags: tuple[str, ...] = ()  # zero or more strings; tuple, not list, to
    # keep the record genuinely immutable/hashable

    def __post_init__(self) -> None:
        missing = [
            f
            for f in ("url", "published")
            if not getattr(self, f) or not str(getattr(self, f)).strip()
        ]
        if missing:
            raise LinkBlogError("missing_fields", fields=missing)

        try:
            dt = datetime.fromisoformat(self.published)
        except ValueError as exc:
            raise LinkBlogError("invalid_timestamp", fields=["published"]) from exc
        if dt.tzinfo is None:
            raise LinkBlogError("invalid_timestamp", fields=["published"])

        _check_text_fields(self.url, self.tags)

        # Normalize tags here too (not just in from_dict) so direct
        # construction, as in LinkPost(url=..., published=..., tags=["a","b"]),
        # gets the same immutable/hashable guarantee as from_dict-built
        # records, instead of silently keeping a mutable list around until
        # something tries to hash it.
        object.__setattr__(self, "tags", tuple(self.tags))

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "LinkPost":
        try:
            merged = {**_DEFAULTS, **d}
            url = merged.get("url", "")
            published = merged.get("published", "")
            comment = merged.get("comment", "")
            tags = merged.get("tags", ())
            return cls(url=url, published=published, comment=comment, tags=tags)
        except (TypeError, KeyError, AttributeError) as exc:
            raise LinkBlogError("invalid_json") from exc
