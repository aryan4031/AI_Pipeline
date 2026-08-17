import json
from datetime import datetime, timezone
from .config import STARTUP_LIMIT
from .entity_resolver import canonicalize, mapping_row

URL = "https://yc-oss.github.io/api/companies/all.json"

async def collect_startups(http):
    body, _ = await http.get(URL)
    data = json.loads(body)
    rows, mappings = [], []
    for c in data[:STARTUP_LIMIT]:
        name = c.get("name")
        source_url = c.get("url") or f"https://www.ycombinator.com/companies/{c.get('slug','')}"
        canonical = canonicalize(name)
        employees = c.get("team_size")
        rows.append({
            "schemaVersion":"1.0", "recordType":"STARTUP",
            "source.name":"Y Combinator Directory", "source.url":source_url,
            "content.entityName":canonical,
            "content.data.employeeCount":employees,
            "collectedAt":datetime.now(timezone.utc).isoformat()
        })
        mappings.append(mapping_row(name, canonical, source_url))
    return rows, mappings
