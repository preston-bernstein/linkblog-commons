"""Property tests: the invariants of `LinkPost` and `hugo_render` hold for any valid input."""

import tempfile
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st

from linkblog_commons.errors import LinkBlogError
from linkblog_commons.record import LinkPost
from linkblog_commons.render import hugo_render

_SEPARATORS = (chr(0x2028), chr(0x2029))  # line and paragraph separator
_PUBLISHED = "2026-08-15T10:00:00+00:00"
_HOSTS = st.from_regex(r"[a-z][a-z0-9]{0,20}(\.[a-z]{2,6})+", fullmatch=True)
_PATHS = st.from_regex(r"(/[A-Za-z0-9._~-]{0,12}){0,4}", fullmatch=True)
_URLS = st.builds(
    lambda scheme, host, path: f"{scheme}://{host}{path}",
    st.sampled_from(["http", "https"]),
    _HOSTS,
    _PATHS,
)
_CLEAN_TEXT = st.text(
    alphabet=st.characters(blacklist_categories=("Cc", "Cs"), blacklist_characters=_SEPARATORS),
    max_size=30,
)
_TAGS = st.lists(_CLEAN_TEXT, max_size=4)
_CONTROL = st.sampled_from(["\x00", "\n", "\r", "\t", "\x1f", "\x7f", *_SEPARATORS])


@given(url=_URLS, comment=_CLEAN_TEXT, tags=_TAGS)
def test_a_valid_record_keeps_its_fields_and_freezes_its_tags(
    url: str, comment: str, tags: list[str]
) -> None:
    post = LinkPost(url=url, published=_PUBLISHED, comment=comment, tags=tags)
    assert (post.url, post.comment) == (url, comment)
    assert post.tags == tuple(tags)
    same = LinkPost(url=url, published=_PUBLISHED, comment=comment, tags=tuple(tags))
    assert hash(post) == hash(same)


@given(url=_URLS, control=_CONTROL, position=st.integers(min_value=0, max_value=40))
def test_a_control_character_anywhere_in_the_url_is_rejected(
    url: str, control: str, position: int
) -> None:
    cut = position % (len(url) + 1)
    with pytest.raises(LinkBlogError) as exc_info:
        LinkPost(url=url[:cut] + control + url[cut:], published=_PUBLISHED)
    assert exc_info.value.code in {"invalid_url", "missing_fields"}


@given(url=_URLS, tags=_TAGS)
def test_rendering_twice_gives_the_same_file(url: str, tags: list[str]) -> None:
    post = LinkPost(url=url, published=_PUBLISHED, tags=tuple(tags))
    with tempfile.TemporaryDirectory() as tmp:
        first = hugo_render(post, tmp)
        text = first.read_text(encoding="utf-8")
        second = hugo_render(post, tmp)
        assert second == first
        assert second.read_text(encoding="utf-8") == text
        assert text.startswith("---\n")
        assert first.parent == Path(tmp)
        assert first.name.startswith("2026-08-15-")
