"""Retry calls that can fail for temporary reasons, such as network errors."""

import logging
import time
from collections.abc import Callable

MAX_ATTEMPTS = 5
FIRST_DELAY_SECONDS = 10


def retry[T](
    call: Callable[[], T],
    retry_on: type[Exception] | tuple[type[Exception], ...],
    description: str,
) -> T:
    """
    Return the result of `call`, trying again if it raises `retry_on`.

    The wait doubles after each failure, and the last failure is raised.
    """
    delay = FIRST_DELAY_SECONDS
    for attempt in range(1, MAX_ATTEMPTS):
        try:
            return call()
        except retry_on as error:
            logging.warning(
                f"{description} failed (attempt {attempt} of {MAX_ATTEMPTS}), "
                f"retrying in {delay} seconds: {error}"
            )
            time.sleep(delay)
            delay *= 2

    return call()
