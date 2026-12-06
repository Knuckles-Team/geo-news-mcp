---
name: geo-news-operations
skill_type: skill
domain: connector
description: >-
  Read GDELT coded events and page titles through the connector's MCP
  tools. Use when answering questions about coded events, their places,
  categories or severity.
---

# Geo News operations

1. Read the coded events with `geo_news_get_coded_events`, naming the window
   (`hours`, 1 to 72) the read covers; pair titles with `geo_news_get_page_titles`
   (`stamp`, a GDELT quarter-hour stamp) when a story needs one.
2. A report is the story — its article, its place and GDELT's own coding —
   never who did what: GDELT's actor fields are machine-coded and often
   wrong, so serve actor codes only and never a natural person's name.
3. Never invent a story, a place or a title the exports do not carry, and
   cite the GDELT Project with every read.
4. Categories and severity are rules over GDELT's own fields and its
   Goldstein scale: the connector reads them, the engine weighs them.
