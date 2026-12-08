"""Offline tests for stream request logic.

Copyright (c) 2026 Edgar-Ramírez Mondragón
"""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta

import pytest
import requests

from tap_toggl import streams
from tap_toggl.client import TogglStream
from tap_toggl.tap import TapToggl

START_DATE = datetime(2020, 1, 1, tzinfo=UTC)


def _stream(name: str) -> TogglStream:
    tap = TapToggl(config={"api_token": "token"}, validate_config=False)
    stream = tap.streams[name]
    assert isinstance(stream, TogglStream)
    return stream


def _response(payload: object) -> requests.Response:
    response = requests.Response()
    response._content = json.dumps(payload).encode()  # noqa: SLF001
    response.status_code = 200
    return response


@pytest.mark.parametrize(
    ("stream_name", "extra_params"),
    [
        pytest.param("clients", {}, id="clients"),
        pytest.param("projects", {"include_archived": "true"}, id="projects"),
        pytest.param("tags", {}, id="tags"),
        pytest.param("tasks", {"include_not_active": "true"}, id="tasks"),
        pytest.param("workspaces", {}, id="workspaces"),
    ],
)
def test_since_param(
    monkeypatch: pytest.MonkeyPatch,
    stream_name: str,
    extra_params: dict[str, str],
) -> None:
    """Incremental `/me` streams send the starting timestamp as `since`."""
    stream = _stream(stream_name)
    monkeypatch.setattr(stream, "get_starting_timestamp", lambda _: START_DATE)

    params = stream.get_url_params(None, None)

    assert params == {"since": int(START_DATE.timestamp()), **extra_params}


def test_time_entries_since_is_capped(monkeypatch: pytest.MonkeyPatch) -> None:
    """The time entries `since` parameter can't be older than 90 days."""
    stream = _stream("time_entries")
    monkeypatch.setattr(stream, "get_starting_timestamp", lambda _: START_DATE)

    params = stream.get_url_params(None, None)

    oldest = datetime.now(UTC) - timedelta(days=90)
    assert abs(params["since"] - oldest.timestamp()) < 60  # noqa: PLR2004


@pytest.mark.parametrize("stream_name", ["me", "organizations"])
def test_no_since_param(monkeypatch: pytest.MonkeyPatch, stream_name: str) -> None:
    """Streams whose endpoint doesn't support `since` don't send it."""
    stream = _stream(stream_name)
    monkeypatch.setattr(stream, "get_starting_timestamp", lambda _: START_DATE)

    assert stream.get_url_params(None, None) == {}


def test_organization_child_contexts_only_for_admins() -> None:
    """Organization child streams only sync for organizations the user administers."""
    stream = _stream("organizations")

    admin = {"id": 1, "admin": True, "owner": False}
    owner = {"id": 2, "admin": False, "owner": True}
    member = {"id": 3, "admin": False, "owner": False}

    assert list(stream.generate_child_contexts(admin, None)) == [{"organization_id": 1}]
    assert list(stream.generate_child_contexts(owner, None)) == [{"organization_id": 2}]
    assert list(stream.generate_child_contexts(member, None)) == []


def test_organization_users_pagination() -> None:
    """Organization users are paginated by page number until a short page."""
    stream = _stream("organization_users")
    assert isinstance(stream, streams.OrganizationUsers)

    assert stream.get_url_params({"organization_id": 1}, None) == {
        "page": 1,
        "per_page": stream.page_size,
    }
    assert stream.get_url_params({"organization_id": 1}, 3) == {
        "page": 3,
        "per_page": stream.page_size,
    }

    paginator = streams.TogglPageNumberPaginator(page_size=2)
    assert paginator.has_more(_response([{"id": 1}, {"id": 2}]))
    assert not paginator.has_more(_response([{"id": 1}]))


def test_groups_include_organization_id() -> None:
    """Group records get the parent organization ID."""
    stream = _stream("groups")

    row = stream.post_process({"group_id": 10}, {"organization_id": 1})

    assert row == {"group_id": 10, "organization_id": 1}
