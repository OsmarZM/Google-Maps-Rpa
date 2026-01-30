from __future__ import annotations

import logging
import re
import time
from typing import Callable, Optional, TypeVar

T = TypeVar("T")


def wait(seconds: int | float) -> None:
    time.sleep(seconds)


def safe_text(element) -> Optional[str]:
    try:
        text = element.text
        return text.strip() if text else None
    except Exception:
        return None


def retry(action: Callable[[], T], retries: int = 3, logger: Optional[logging.Logger] = None) -> T:
    for attempt in range(1, retries + 1):
        try:
            return action()
        except Exception as exc:
            if logger:
                logger.warning("Tentativa %s falhou: %s", attempt, exc)
            if attempt == retries:
                raise
            time.sleep(1)
    raise RuntimeError("Retry falhou sem exceção")


def normalize_text(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    clean = re.sub(r"\s+", " ", value).strip()
    return clean or None


def normalize_rating(value: Optional[str]) -> Optional[float]:
    if not value:
        return None
    try:
        return float(value.replace(",", "."))
    except ValueError:
        return None


def normalize_reviews(value: Optional[str]) -> Optional[int]:
    if not value:
        return None
    digits = re.sub(r"\D", "", value)
    return int(digits) if digits else None


def format_duration(seconds: float) -> str:
    total = int(seconds)
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"
