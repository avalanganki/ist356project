# tests/test_collect.py: unit tests for code/collect.py using fake HTTP responses (no network).
from datetime import datetime, timezone

import pytest
import requests

import collect


class FakeResponse:
    def __init__(self, content=b"pb", status_error=None):
        self.content = content
        self._status_error = status_error

    def raise_for_status(self):
        if self._status_error:
            raise self._status_error


def test_save_snapshot_names_file_by_feed_and_time(tmp_path):
    ts = datetime(2026, 12, 13, 20, 30, 5, tzinfo=timezone.utc)
    path = collect.save_snapshot(b"abc", "ACE", ts, tmp_path)
    assert path == tmp_path / "ACE" / "20261213T203005Z.pb"
    assert path.read_bytes() == b"abc"


def test_fetch_feed_rejects_empty_response(monkeypatch):
    monkeypatch.setattr(collect.requests, "get", lambda url, timeout: FakeResponse(content=b""))
    with pytest.raises(ValueError):
        collect.fetch_feed("http://example.test/feed")


def test_collect_once_skips_failing_feed(tmp_path, monkeypatch):
    def fake_get(url, timeout):
        if "bad" in url:
            return FakeResponse(status_error=requests.HTTPError("503"))
        return FakeResponse()

    monkeypatch.setattr(collect.requests, "get", fake_get)
    feeds = {"GOOD": "http://example.test/good", "BAD": "http://example.test/bad"}
    saved = collect.collect_once(feeds, tmp_path)
    assert [p.parent.name for p in saved] == ["GOOD"]
