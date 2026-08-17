import json, re, html
from datetime import datetime, timezone, timedelta
import feedparser
from bs4 import BeautifulSoup
from .config import NEWS_HOURS, JOB_HOURS

NEWS_FEEDS = {
 "TechCrunch AI":"https://techcrunch.com/category/artificial-intelligence/feed/",
 "VentureBeat":"https://venturebeat.com/feed/",
 "Ars Technica":"https://arstechnica.com/ai/feed/",
 "Google AI":"https://blog.google/technology/ai/rss/",
 "Google DeepMind":"https://deepmind.google/blog/rss.xml",
}
JOB_APIS = {
 "Remote OK":"https://remoteok.com/api",
 "Remotive":"https://remotive.com/api/remote-jobs?limit=100",
 "Jobicy":"https://jobicy.com/api/v2/remote-jobs?count=100",
 "Arbeitnow":"https://www.arbeitnow.com/api/job-board-api",
 "Himalayas":"https://himalayas.app/jobs/api",
}

def _dt(entry):
    for key in ("published_parsed","updated_parsed","created_parsed"):
        v = entry.get(key)
        if v:
            return datetime(*v[:6], tzinfo=timezone.utc)
    for key in ("published","updated","date","pubDate"):
        v = entry.get(key)
        if v:
            try:
                from email.utils import parsedate_to_datetime
                return parsedate_to_datetime(v).astimezone(timezone.utc)
            except Exception:
                pass
    return None

def _full_text(entry):
    raw = entry.get("content",[{"value":""}])[0].get("value","") if entry.get("content") else entry.get("summary","")
    return BeautifulSoup(raw or "", "html.parser").get_text(" ", strip=True)

async def collect_news(http):
    cutoff = datetime.now(timezone.utc) - timedelta(hours=NEWS_HOURS)
    out = []
    for name, url in NEWS_FEEDS.items():
        try:
            body, _ = await http.get(url)
            feed = feedparser.parse(body)
            for e in feed.entries:
                dt = _dt(e)
                if dt and dt >= cutoff:
                    out.append({
                        "schemaVersion":"1.0","recordType":"NEWS",
                        "source.name":name,"source.url":e.get("link"),
                        "content.title":e.get("title"),
                        "content.full_text":_full_text(e),
                        "content.date":dt.isoformat(),
                        "collectedAt":datetime.now(timezone.utc).isoformat()
                    })
        except Exception as ex:
            print(f"[WARN] news source failed: {name}: {ex}")
    return out

async def collect_jobs(http):
    cutoff = datetime.now(timezone.utc) - timedelta(hours=JOB_HOURS)
    out = []
    for name, url in JOB_APIS.items():
        try:
            body, _ = await http.get(url)
            data = json.loads(body)
            jobs = data if isinstance(data,list) else data.get("jobs", data.get("data",[]))
            if isinstance(jobs, dict): jobs = jobs.get("jobs",[])
            for j in jobs:
                dt_raw = j.get("publication_date") or j.get("pubDate") or j.get("date") or j.get("created_at")
                dt = None
                if dt_raw:
                    try:
                        dt = datetime.fromisoformat(str(dt_raw).replace("Z","+00:00")).astimezone(timezone.utc)
                    except Exception:
                        pass
                if dt and dt >= cutoff:
                    title = j.get("title") or j.get("jobTitle") or j.get("positionName") or ""
                    company = j.get("company_name") or j.get("companyName") or j.get("company") or ""
                    desc = j.get("description") or j.get("jobDescription") or j.get("jobExcerpt") or ""
                    geo = str(j.get("candidate_required_location") or j.get("jobGeo") or j.get("location") or "")
                    out.append({
                        "schemaVersion":"1.0","recordType":"JOB",
                        "source.name":name,"source.url":j.get("url"),
                        "content.company":company,"content.title":title,
                        "content.date":dt.isoformat(),
                        "content.is_remote":True,
                        "content.role_family":role_family(title, desc),
                        "content.full_text":BeautifulSoup(desc or "", "html.parser").get_text(" ", strip=True),
                        "content.location":geo,
                        "collectedAt":datetime.now(timezone.utc).isoformat()
                    })
        except Exception as ex:
            print(f"[WARN] job source failed: {name}: {ex}")
    return out

def role_family(title, desc):
    t=(title+" "+desc).lower()
    if any(x in t for x in ("machine learning","ml engineer","ai engineer","artificial intelligence","deep learning")): return "AI/ML"
    if any(x in t for x in ("data scientist","data engineer","analytics")): return "Data"
    if any(x in t for x in ("software engineer","backend","frontend","full stack","developer")): return "Engineering"
    if any(x in t for x in ("product manager","product")): return "Product"
    if any(x in t for x in ("research scientist","research")): return "Research"
    return "Other"
