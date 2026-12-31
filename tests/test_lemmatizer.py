"""Test that the WordNet corpus is available before lemmatizing."""

from contextlib import nullcontext

import pytest

from incident_scraper.external.lemmatizer import ensure_wordnet


@pytest.mark.parametrize(
    ("installed", "download_results", "expectation"),
    [
        (True, [], nullcontext()),
        (False, [True], nullcontext()),
        (False, [False, False, True], nullcontext()),
        (False, [False] * 5, pytest.raises(RuntimeError, match="WordNet")),
    ],
    ids=["installed", "downloads", "recovers", "gives-up"],
)
def test_ensure_wordnet(
    monkeypatch, sleeps, installed, download_results, expectation
):
    def find(resource):
        if not installed:
            raise LookupError(resource)

    downloads = []

    def download(corpus):
        downloads.append(corpus)
        return download_results[len(downloads) - 1]

    monkeypatch.setattr("nltk.data.find", find)
    monkeypatch.setattr("nltk.download", download)
    ensure_wordnet.cache_clear()

    with expectation:
        ensure_wordnet()

    assert downloads == ["wordnet"] * len(download_results)
