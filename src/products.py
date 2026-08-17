import json, re
from datetime import datetime, timezone
from .config import PRODUCT_LIMIT, PRODUCTHUNT_TOKEN
from .entity_resolver import canonicalize, mapping_row

PH_URL = "https://api.producthunt.com/v2/api/graphql"

def pricing_from_evidence(text):
    t = (text or "").lower()
    if re.search(r"\bfree\s+forever\b|\bcompletely free\b", t): return "FREE"
    if "freemium" in t: return "FREEMIUM"
    if re.search(r"\benterprise pricing\b|\benterprise plan\b", t): return "ENTERPRISE"
    if re.search(r"\bpaid plan\b|\bpaid plans\b", t): return "PAID"
    return None

async def collect_products(http):
    rows = []
    mappings = []

    if not PRODUCTHUNT_TOKEN:
        print("WARNING: PRODUCTHUNT_TOKEN not found.")
        return rows, mappings

    query = """
    query {
      posts(first: 100, order: NEWEST) {
        edges {
          node {
            name
            tagline
            description
            url
          }
        }
      }
    }
    """

    try:
        response = await http.session.post(
            PH_URL,
            json={"query": query},
            headers={
                "Authorization": f"Bearer {PRODUCTHUNT_TOKEN}",
                "Content-Type": "application/json",
            },
        )

        data = await response.json()

        edges = data.get("data", {}).get("posts", {}).get("edges", [])

        for edge in edges:
            node = edge["node"]

            startup = canonicalize(node.get("name", ""))

            mappings.append(
                mapping_row(
                    node.get("name", ""),
                    startup,
                    node.get("url", ""),
                )
            )

            rows.append({
                "schemaVersion": "1.0",
                "recordType": "PRODUCT",
                "source.name": "Product Hunt",
                "source.url": node.get("url"),
                "content.startupName": startup,
                "content.productName": node.get("name"),
                "content.pricingModel": pricing_from_evidence(
                    (node.get("description") or "")
                    + " "
                    + (node.get("tagline") or "")
                ),
                "collectedAt": datetime.now(timezone.utc).isoformat(),
            })

        print(f"Collected {len(rows)} products from Product Hunt")

    except Exception as e:
        print("Product Hunt API Error:", e)

    return rows, mappings

