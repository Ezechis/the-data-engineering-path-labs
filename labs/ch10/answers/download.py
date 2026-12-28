"""Ask for a file, try again when it is worth it, and save all of it or nothing."""

import logging
import time
from collections.abc import Callable
from datetime import date
from pathlib import Path

import requests

from fetcher.settings import Settings

FIRST_WAIT = 1  # seconds; it doubles after every try
WORTH_ANOTHER_TRY = {429, 500, 502, 503, 504}
HEADINGS = b"rate_date,currency,buying,central,selling\n"

logger = logging.getLogger(__name__)


class FetchError(Exception):
    """The file could not be fetched, and asking again now will not help."""


class NotPublished(FetchError):
    """There is nothing at that address."""


class TryAgain(Exception):
    """This try failed. The next one may not."""


def ask_once(url: str, settings: Settings) -> bytes:
    """Ask for a file once, and decide what the answer means.

    Returns:
        The whole body.

    Raises:
        TryAgain: If the same request may work in a moment.
        NotPublished: If there is nothing at the address.
        FetchError: If the request will never work as it is.
    """
    headers = {}
    if settings.key:
        headers["Authorization"] = f"Bearer {settings.key}"
    try:
        answer = requests.get(url, headers=headers, timeout=settings.timeout)
    except requests.Timeout:
        raise TryAgain(f"no answer within {settings.timeout:g} s") from None
    except requests.exceptions.SSLError:
        raise FetchError(f"{url} could not prove who it is") from None
    except (requests.ConnectionError, requests.exceptions.ChunkedEncodingError):
        raise TryAgain("the connection was lost") from None

    said = f"{answer.status_code} {answer.reason}"
    if answer.status_code == 200:
        return answer.content
    if answer.status_code == 404:
        raise NotPublished(f"there is nothing at {url}")
    if answer.status_code in WORTH_ANOTHER_TRY:
        raise TryAgain(f"the server said {said}")
    raise FetchError(f"the server said {said} for {url}")


def fetch(url: str, settings: Settings, sleep: Callable[[float], None] = time.sleep) -> bytes:
    """Ask for a file, and try again after a wait if that may help.

    Args:
        url: What to ask for.
        settings: The key, the timeout, and how many tries.
        sleep: What to call in order to wait. A test can give one that does not.

    Raises:
        FetchError: If it cannot be fetched, or the tries have run out.
    """
    wait = FIRST_WAIT
    for number in range(1, settings.tries + 1):
        try:
            return ask_once(url, settings)
        except TryAgain as problem:
            if number == settings.tries:
                raise FetchError(f"gave up after {number} tries: {problem}") from None
            logger.warning("try %d of %d: %s. Waiting %d s", number, settings.tries, problem, wait)
        sleep(wait)
        wait = wait * 2


def save(body: bytes, target: Path) -> bool:
    """Save a file so that nobody ever sees half of it under its real name.

    Returns:
        False if the same bytes were there already, and nothing was done.
    """
    if target.exists() and target.read_bytes() == body:
        return False
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_name(target.name + ".partial")
    partial.write_bytes(body)
    partial.replace(target)
    return True


def download_day(
    day: date, settings: Settings, folder: Path, sleep: Callable[[float], None] = time.sleep
) -> tuple[Path, bool]:
    """Fetch one day's file into a folder.

    Returns:
        Where it is, and whether anything was written.
    """
    name = f"{day.isoformat()}.csv"
    body = fetch(f"{settings.url}/{name}", settings, sleep)
    if not body.startswith(HEADINGS):
        raise FetchError(f"{name} does not begin with the headings of a file of rates")
    return folder / name, save(body, folder / name)
