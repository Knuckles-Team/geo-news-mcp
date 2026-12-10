"""MCP connector for the GDELT geopolitical news events."""

from scion_sdk.connector import Connector

from .api_client import Api
from .auth import get_client

connector = Connector(
    api=Api,
    get_client=get_client,
    instructions=(
        "Operate the GDELT coded events. Read the coded events of a window "
        "and the page titles of a quarter hour; a report is the story — its "
        "article, its place and GDELT's own coding — never who did what: "
        "GDELT's actor fields are machine-coded and often wrong, and this "
        "surface serves actor codes only, never names."
    ),
)
