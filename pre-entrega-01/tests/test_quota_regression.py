from types import SimpleNamespace as NS

import pytest

from llm_client.resilience import classify, delay


@pytest.mark.parametrize(
    "body",
    [
        {
            "code": "credit_balance_exhausted",
            "type": "insufficient_quota",
        },
        {
            "code": "credit_balance_exhausted",
        },
        {
            "code": "unknown_code",
            "type": "insufficient_quota",
        },
        {
            "error": {
                "code": "credit_balance_exhausted",
                "type": "insufficient_quota",
            },
        },
    ],
)
@pytest.mark.parametrize("retry_after", [None, "2"])
def test_exhausted_quota_is_never_retried(body, retry_after):
    exc = NS(
        status_code=429,
        body=body,
        response=NS(
            headers={"retry-after": retry_after}
        ),
    )

    error = classify(exc)

    assert error.category == "quota"
    assert error.retryable is False

    config = NS(
        max_retries=2,
        max_retry_delay=10,
    )

    assert delay(error, 0, config) is None
