import math
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

from llm_client.exceptions import LLMError


def retry_after(value):
    if value is None:
        return None
    try:
        seconds = float(value)
    except (ValueError, TypeError):
        try:
            seconds = max(0, (parsedate_to_datetime(value) - datetime.now(timezone.utc)).total_seconds())
        except (ValueError, TypeError, OverflowError):
            return None
    return seconds if math.isfinite(seconds) and seconds >= 0 else None


def classify(exc):
    name = type(exc).__name__
    if name == 'APITimeoutError':
        return LLMError('timeout', True)
    if name == 'APIConnectionError':
        return LLMError('connection', True)
    status = getattr(exc, 'status_code', None)
    body = getattr(exc, 'body', None)
    body = body if isinstance(body, dict) else {}
    detail = body.get('error', body)
    detail = detail if isinstance(detail, dict) else {}
    codes = (
        detail.get('code'),
        detail.get('type'),
        getattr(exc, 'code', None),
        getattr(exc, 'type', None),
    )
    headers = getattr(getattr(exc, 'response', None), 'headers', {})
    wait = retry_after(headers.get('retry-after'))
    quota_codes = (
        'insufficient_quota',
        'billing_hard_limit_reached',
        'credit_balance_too_low',
        'credit_balance_exhausted',
    )
    if any(code in quota_codes for code in codes):
        return LLMError('quota')
    if status in (401, 403):
        return LLMError('authentication')
    if status == 429:
        return LLMError('rate_limit', wait is not None or 'rate_limit_exceeded' in codes, wait)
    if status in (408, 500, 502, 503, 504, 529):
        return LLMError('provider', True, wait)
    if isinstance(status, int) and 400 <= status < 500:
        return LLMError('invalid_request')
    return LLMError('provider')


def delay(error, attempt, config):
    if not error.retryable or attempt >= config.max_retries:
        return None
    wait = max(min(config.max_retry_delay, 2 ** min(attempt, 100)), error.retry_after_seconds or 0)
    return wait if wait <= config.max_retry_delay else None
