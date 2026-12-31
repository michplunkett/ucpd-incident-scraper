"""Test retrying of calls that fail for temporary reasons."""

import pytest

from incident_scraper.utils.retry import MAX_ATTEMPTS, retry


def failing_call(failures: int, error: type[Exception]):
    """Build a call that raises `error` `failures` times, then succeeds."""
    remaining = [error] * failures

    def call():
        if remaining:
            raise remaining.pop()("nope")
        return "done"

    return call


@pytest.mark.parametrize(
    ("failures", "expected_sleeps"),
    [(0, []), (1, [10]), (MAX_ATTEMPTS - 1, [10, 20, 40, 80])],
)
def test_returns_the_result_once_the_call_succeeds(
    sleeps, failures, expected_sleeps
):
    result = retry(failing_call(failures, OSError), OSError, "A call")

    assert result == "done"
    assert sleeps == expected_sleeps


@pytest.mark.parametrize(
    ("failures", "error", "expected_sleeps"),
    [
        (MAX_ATTEMPTS, OSError, [10, 20, 40, 80]),
        # Errors that weren't asked for are raised immediately.
        (1, ValueError, []),
    ],
    ids=["out-of-attempts", "unlisted-error"],
)
def test_raises_the_error(sleeps, failures, error, expected_sleeps):
    with pytest.raises(error):
        retry(failing_call(failures, error), OSError, "A call")

    assert sleeps == expected_sleeps
