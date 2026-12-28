"""Where the address and the key come from: the environment, and never the code."""

import os
from dataclasses import dataclass, field


class SettingsError(ValueError):
    """A setting is missing, or it makes no sense."""


@dataclass(frozen=True)
class Settings:
    """What the fetcher has to be told."""

    url: str
    key: str = field(default="", repr=False)
    timeout: float = 10
    tries: int = 4


def read_settings() -> Settings:
    """Read the settings from environment variables.

    Raises:
        SettingsError: If the address is missing, or a number is not a sensible one.
    """
    url = os.environ.get("RATES_URL", "")
    if not url:
        raise SettingsError("RATES_URL is not set. Is your .env file switched on?")
    try:
        timeout = float(os.environ.get("RATES_TIMEOUT", "10"))
        tries = int(os.environ.get("RATES_TRIES", "4"))
    except ValueError:
        raise SettingsError("RATES_TIMEOUT and RATES_TRIES must be numbers") from None
    if timeout <= 0 or tries < 1:
        raise SettingsError("RATES_TIMEOUT must be above 0, and RATES_TRIES at least 1")
    return Settings(url.rstrip("/"), os.environ.get("RATES_KEY", ""), timeout, tries)
