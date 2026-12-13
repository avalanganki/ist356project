# tests/test_acquire.py: unit tests for code/acquire.py using a fake HTTP response (no network).
import pytest
import requests

import acquire
import os
import time


class FakeResponse:
    def __init__(self, content=b"zipbytes", status_error=None):
        self.content = content
        self._status_error = status_error

    def raise_for_status(self):
        if self._status_error:
            raise self._status_error


def test_downloads_once_then_uses_cache(tmp_path, monkeypatch):
    calls = []

    def fake_get(url, timeout):
        calls.append(url)
        return FakeResponse()

    monkeypatch.setattr(acquire.requests, "get", fake_get)
    dest = tmp_path / "gtfs.zip"
    assert acquire.download_static_schedule("http://example.test/x.zip", dest).read_bytes() == b"zipbytes"
    acquire.download_static_schedule("http://example.test/x.zip", dest)
    assert len(calls) == 1


def test_http_error_raises_and_leaves_no_file(tmp_path, monkeypatch):
    err = requests.HTTPError("403 Forbidden")
    monkeypatch.setattr(acquire.requests, "get", lambda url, timeout: FakeResponse(status_error=err))
    dest = tmp_path / "gtfs.zip"
    with pytest.raises(requests.HTTPError):
        acquire.download_static_schedule("http://example.test/x.zip", dest)
    assert not dest.exists()

def _make_stale(path):
    old = time.time() - 48 * 3600
    os.utime(path, (old, old))


def test_stale_cache_is_refreshed(tmp_path, monkeypatch):
    dest = tmp_path / "gtfs.zip"
    dest.write_bytes(b"old")
    _make_stale(dest)
    monkeypatch.setattr(acquire.requests, "get", lambda url, timeout: FakeResponse(b"new"))
    assert acquire.download_static_schedule("http://example.test/x.zip", dest, max_age_hours=12).read_bytes() == b"new"


def test_failed_refresh_falls_back_to_stale_copy(tmp_path, monkeypatch):
    dest = tmp_path / "gtfs.zip"
    dest.write_bytes(b"old")
    _make_stale(dest)
    err = requests.HTTPError("503")
    monkeypatch.setattr(acquire.requests, "get", lambda url, timeout: FakeResponse(status_error=err))
    assert acquire.download_static_schedule("http://example.test/x.zip", dest, max_age_hours=12).read_bytes() == b"old"