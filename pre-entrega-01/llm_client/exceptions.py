class LLMError(Exception):
    def __init__(self, category: str, retryable: bool = False, retry_after_seconds=None):
        self.category = category
        self.retryable = retryable
        self.retry_after_seconds = retry_after_seconds
        super().__init__(f'LLM operation failed: {category}')
