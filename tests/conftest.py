"""Shared test setup.

The app no longer skips CSRF checks based on the User-Agent header, so the test
client does what the browser UI does: it sends the double-submit token.
"""

from starlette.requests import cookie_parser
from starlette.testclient import TestClient

from webapp.csrf import CSRF_COOKIE_NAME

_send = TestClient.send


def _send_with_csrf(self, request, *args, **kwargs):
    # Tests that set their own User-Agent exercise CSRF enforcement: leave them be.
    unsafe = request.method in {"POST", "PUT", "PATCH", "DELETE"}
    if unsafe and request.headers.get("user-agent") == "testclient":
        cookie = request.headers.get("cookie", "")
        token = cookie_parser(cookie).get(CSRF_COOKIE_NAME)
        if token is None:
            token = "t" * 43
            pair = f"{CSRF_COOKIE_NAME}={token}"
            request.headers["cookie"] = f"{cookie}; {pair}" if cookie else pair
        request.headers.setdefault("x-csrf-token", token)
    return _send(self, request, *args, **kwargs)


TestClient.send = _send_with_csrf
