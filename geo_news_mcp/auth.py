"""The one place the geo-news client is declared, from SDK components."""

from scion_sdk.auth.declare import NoAuth, client_factory

from .api_client import Api

# GDELT's exports are plain downloads: no key, no token (GEV reads the same
# files keyless). Auth scheme, TLS profile, delegation, retries and credential
# rotation are SDK components; a public download carries no credential.
_http = client_factory(
    url_env="GEO_NEWS_BASE_URL",
    auth=NoAuth(),
    tls="geo-news",
    delegation=False,
)


def get_client() -> Api:
    """Return the geo-news client over the SDK-governed HTTP client."""
    return Api(_http())
