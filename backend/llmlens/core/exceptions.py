"""Application-level exceptions."""

from fastapi import HTTPException, status


class LLMLensError(Exception):
    """Base exception for LLMLens."""

    def __init__(self, message: str = "An error occurred"):
        self.message = message
        super().__init__(self.message)


class BrandNotFoundError(LLMLensError):
    def __init__(self, brand_id: int):
        super().__init__(f"Brand with id {brand_id} not found")


class LLMProviderError(LLMLensError):
    def __init__(self, provider: str, message: str):
        super().__init__(f"LLM provider '{provider}' error: {message}")


class QueryExecutionError(LLMLensError):
    def __init__(self, message: str):
        super().__init__(f"Query execution failed: {message}")


class AnalysisError(LLMLensError):
    def __init__(self, message: str):
        super().__init__(f"Analysis failed: {message}")


def not_found(detail: str = "Resource not found") -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


def bad_request(detail: str = "Bad request") -> HTTPException:
    return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)
