from unittest.mock import MagicMock

import pytest

from src.ingestion import extract


def make_response():

    return {
        "errors": [],
        "results": 1,
        "paging": {
            "current": 1,
            "total": 1,
        },
        "response": [
            {"id": 42},
        ],
    }


def test_valid_response():

    extract.validate_response(
        make_response()
    )


@pytest.mark.parametrize(
    "field,value,message",
    [
        ("errors", {"api": "error"}, "contains errors"),
        ("response", None, "Invalid API response"),
        (
            "paging",
            {"current": 1, "total": 2},
            "Incomplete response",
        ),
        ("results", 2, "Response count"),
    ],
)
def test_invalid_response(field, value, message):

    data = make_response()

    data[field] = value

    with pytest.raises(ValueError, match=message):

        extract.validate_response(data)


def test_cache_hit(monkeypatch):

    data = make_response()

    downloader = MagicMock()

    monkeypatch.setattr(
        extract,
        "load_json",
        MagicMock(return_value=data),
    )

    result = extract.load_or_download(
        "sample.json",
        downloader,
    )

    assert result == data

    downloader.assert_not_called()


def test_cache_miss(monkeypatch):

    data = make_response()

    downloader = MagicMock(
        return_value=data
    )

    save = MagicMock()

    monkeypatch.setattr(
        extract,
        "load_json",
        MagicMock(
            side_effect=FileNotFoundError
        ),
    )

    monkeypatch.setattr(
        extract,
        "save_json",
        save,
    )

    result = extract.load_or_download(
        "sample.json",
        downloader,
    )

    assert result == data

    downloader.assert_called_once_with()

    save.assert_called_once_with(
        data,
        "sample.json",
    )


def test_refresh_bypasses_cache(monkeypatch):

    data = make_response()

    downloader = MagicMock(
        return_value=data
    )

    load = MagicMock()
    save = MagicMock()

    monkeypatch.setattr(
        extract,
        "load_json",
        load,
    )

    monkeypatch.setattr(
        extract,
        "save_json",
        save,
    )

    extract.load_or_download(
        "sample.json",
        downloader,
        refresh=True,
    )

    load.assert_not_called()

    downloader.assert_called_once_with()

    save.assert_called_once_with(
        data,
        "sample.json",
    )


def test_invalid_download_not_cached(monkeypatch):

    data = make_response()

    data["results"] = 999

    save = MagicMock()

    monkeypatch.setattr(
        extract,
        "save_json",
        save,
    )

    with pytest.raises(ValueError):

        extract.load_or_download(
            "sample.json",
            lambda: data,
            refresh=True,
        )

    save.assert_not_called()