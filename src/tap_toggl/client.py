"""REST client handling, including TogglStream base class.

Copyright (c) 2026 Edgar-Ramírez Mondragón
"""

from __future__ import annotations

import datetime as dt
import math
from typing import TYPE_CHECKING, Any, ClassVar, override

from requests.auth import HTTPBasicAuth
from singer_sdk import RESTStream

if TYPE_CHECKING:
    from singer_sdk.helpers.types import Context


class TogglStream(RESTStream[Any]):
    """Toggl stream class."""

    url_base = "https://api.track.toggl.com/api/v9"
    records_jsonpath = "$[*]"
    next_page_token_jsonpath = "$.next_page"  # noqa: S105

    #: Whether the endpoint accepts a ``since`` UNIX timestamp query parameter to
    #: retrieve only records created, modified or deleted after it.
    supports_since: ClassVar[bool] = False

    #: How far back the ``since`` parameter can go, if the API limits it.
    max_since_age: ClassVar[dt.timedelta | None] = None

    @override
    @property
    def authenticator(self) -> HTTPBasicAuth:
        """Get an authenticator for the Toggl API."""
        if api_token := self.config.get("api_token"):
            return HTTPBasicAuth(api_token, "api_token")
        if username := self.config.get("username"):
            password = self.config.get("password")
            return HTTPBasicAuth(username, password)  # type: ignore[arg-type]  # ty: ignore[no-matching-overload]

        msg = "Invalid auth configuration"
        raise ValueError(msg)

    @override
    def get_url_params(
        self,
        context: Context | None,
        next_page_token: Any | None,
    ) -> dict[str, Any]:
        """Get URL query parameters for the Toggl API."""
        params: dict[str, Any] = {}
        if self.supports_since and (since := self.get_starting_timestamp(context)):
            if self.max_since_age is not None:
                oldest = dt.datetime.now(dt.UTC) - self.max_since_age
                if since < oldest:
                    self.logger.info(
                        "'since' cannot be older than %s, setting it to %s",
                        self.max_since_age,
                        oldest,
                    )
                    since = oldest
            params["since"] = math.floor(since.timestamp())
        return params
