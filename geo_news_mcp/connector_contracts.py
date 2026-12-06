"""What the geo-news surface declares: tool use, links, data locations and roles.

The SDK serves these as the `ontology://` contracts resource and answers "how
do I do task X" from them. Every tool is called by a step and named by a link.
The location names the GDELT instance the surface reads and the tool that
reads it; the connector declares no ingest stream (CONN-GEO-NEWS-MCP-R002:
coded events have no class in the geospatial vocabulary) and its own ontology
declares only its sync-lifecycle bookkeeping (CONN-GEO-NEWS-MCP-R003).
"""

from scion_sdk.surface_contracts import (
    BusinessRole,
    DataLocation,
    Refusal,
    SurfaceLink,
    ToolStep,
    ToolUseContract,
)

CONTRACTS = (
    ToolUseContract(
        "read-coded-events",
        (
            ToolStep(
                "geo_news_get_coded_events",
                params=("hours",),
                result=("hours", "stamps", "stories", "source"),
                refusals=(
                    Refusal(
                        "BAD_WINDOW",
                        "the window is not a whole number of hours within 1 to 72",
                    ),
                    Refusal(
                        "ACQUISITION_LIMIT",
                        "a GDELT export exceeds the acquisition limit or is unreadable",
                    ),
                ),
            ),
            ToolStep(
                "geo_news_get_page_titles",
                params=("stamp",),
                result=("stamp", "titles", "source"),
                refusals=(
                    Refusal(
                        "BAD_STAMP",
                        "the stamp is not a GDELT quarter-hour stamp (twelve digits and 00)",
                    ),
                    Refusal(
                        "ACQUISITION_LIMIT",
                        "the GDELT export exceeds the acquisition limit or is unreadable",
                    ),
                ),
            ),
        ),
    ),
)
LINKS = (
    SurfaceLink(
        "read-coded-events",
        tools=(
            "geo_news_get_coded_events",
            "geo_news_get_page_titles",
        ),
        prompts=("geo-news-operator", "geo-news-steward"),
        skills=("geo-news-operations",),
    ),
)
LOCATIONS = (
    DataLocation(
        "geo_news_gdelt_coded_events",
        ("CodedEvent",),
        "GEO_NEWS_BASE_URL",
        "geo_news_get_coded_events",
        federation_key="event_id",
    ),
)
ROLES = (BusinessRole("steward", tasks=("read-coded-events",)),)
