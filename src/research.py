import asyncio, re, xml.etree.ElementTree as ET, json
from datetime import datetime, timezone
from .config import PAPER_LIMIT, GITHUB_TOKEN

ARXIV = "https://export.arxiv.org/api/query?search_query=cat:cs.AI&start=0&max_results={}&sortBy=submittedDate&sortOrder=descending"
GITHUB = "https://api.github.com/repos/"

async def collect_research(http):
    body, _ = await http.get(ARXIV.format(PAPER_LIMIT))
    root = ET.fromstring(body)
    ns = {"a":"http://www.w3.org/2005/Atom"}
    papers = []
    for e in root.findall("a:entry", ns):
        title = " ".join((e.findtext("a:title", "", ns) or "").split())
        authors = [a.findtext("a:name","",ns) for a in e.findall("a:author",ns)]
        paper_url = e.findtext("a:id","",ns)
        published = e.findtext("a:published","",ns)
        comment = e.findtext("a:comment","",ns) or ""
        text = (e.findtext("a:summary","",ns) or "") + " " + comment
        github_url = None
        m = re.search( r"https?://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)?",
    text,
    )
        if m:
            github_url = m.group(0).rstrip(").,")
        stars = 0
        if github_url:
            path = github_url.replace("https://github.com/","").rstrip("/")
            if path.count("/") >= 1:
                try:
                    headers = {"Accept":"application/vnd.github+json"}
                    if GITHUB_TOKEN: headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"
                    b, _ = await http.get(GITHUB + path, headers=headers)
                    repo = json.loads(b)
                    stars = int(repo.get("stargazers_count",0))
                except Exception as e:
                           print(f"GitHub lookup failed: {e}")
                           stars = 0
        papers.append({
            "schemaVersion":"1.0","recordType":"RESEARCH_PAPER",
            "source.name":"arXiv","source.url":paper_url,
            "content.title":title,"content.authors":json.dumps(authors),
            "content.paper_url":paper_url,"content.github_url":github_url,
            "content.github_stars":stars,
            "content.published_date":published,
            "collectedAt": datetime.now(timezone.utc).isoformat(),
        })
    return papers
