"""The connector's own MCP registrations: the bundled GDELT codebook.

The SDK derives one operation tool per :class:`~geo_news_mcp.api_client.Api`
method. The GDELT codebook — the CAMEO root codes, the quad classes, the place
types and the columns this surface reads — is static reference data bundled
with the package; beside the event reads, the connector declares it as an MCP
data resource — the connector-surface standard's "at least one declared data
resource" (``PIPE-GATES-R014``), served here with ``@<server>.resource``
because this connector declares no ingest stream (CONN-GEO-NEWS-MCP-R002).
"""

from __future__ import annotations

from typing import Any

from .api_client import reference_document


def register_reference_tools(mcp: Any) -> None:
    """Serve the bundled GDELT codebook as an MCP data resource."""

    @mcp.resource("reference://gdelt-codebook")
    def gdelt_codebook() -> dict[str, Any]:
        """The GDELT codebook: CAMEO roots, quad classes, place types, columns read."""
        return reference_document("gdelt-codebook.json")
