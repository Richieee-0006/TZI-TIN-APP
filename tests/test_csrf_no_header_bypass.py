"""A client supplied User-Agent must not switch off CSRF protection."""

import asyncio

import pytest
from fastapi import HTTPException
from starlette.requests import Request
from starlette.responses import Response

from webapp.csrf import validate_csrf


def test_testclient_user_agent_does_not_bypass_csrf(monkeypatch):
    monkeypatch.delenv("TESTING", raising=False)

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    request = Request(
        {"type": "http", "method": "POST", "headers": [(b"user-agent", b"testclient")]},
        receive,
    )
    with pytest.raises(HTTPException) as error:
        asyncio.run(validate_csrf(request, Response()))
    assert error.value.status_code == 403
