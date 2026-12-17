from types import SimpleNamespace as NS

import pytest

from llm_client.resilience import classify, delay, retry_after


@pytest.mark.parametrize('status,code,header,category,retry', [(429,'insufficient_quota','1','quota',False),(429,None,None,'rate_limit',False),(429,None,'2','rate_limit',True),(401,None,None,'authentication',False),(503,None,None,'provider',True),(400,None,None,'invalid_request',False)])
def test_classification(status, code, header, category, retry):
    error = classify(NS(status_code=status, body={'code':code}, response=NS(headers={'retry-after':header})))
    assert error.category == category
    assert error.retryable == retry
    config = NS(max_retries=2, max_retry_delay=10)
    assert (delay(error, 0, config) is not None) == retry
    assert delay(error, 2, config) is None


@pytest.mark.parametrize('value,expected', [('2',2), ('nan',None), ('-1',None), ('bad',None)])
def test_wait(value, expected):
    assert retry_after(value) == expected
