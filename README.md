# GraphOne / FrontierAtlas — AI Engineer Demo

A production-oriented asynchronous intelligence ingestion pipeline for the demo task.

## What it demonstrates

- Async HTTP ingestion with bounded concurrency.
- Retry/backoff with jitter for transient HTTP failures and 429/5xx.
- 413-safe LLM chunking.
- Multi-provider LLM fallback: Gemini -> Groq. Deterministic extraction remains available when keys are absent.
- 24-hour freshness filtering for news/jobs.
- Source URL provenance on every record.
- YC startup acquisition from a public company dataset.
- ArXiv research-paper acquisition and GitHub repository/star enrichment.
- Product Hunt adapter when `PRODUCTHUNT_TOKEN` is configured.
- Deterministic entity resolution with normalized names + alias/seed mapping.
- Excel export with six tabs.
- Architecture PDF generation.

## Important data-integrity rule

The pipeline NEVER invents missing source facts. Missing fields remain null/empty. Product pricing is populated only when explicit evidence is found; otherwise it remains blank.

## Quick start — Windows / VS Code

```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python run.py
```

If `py` is unavailable, use `python` instead.

## Outputs

After a run:

- `outputs/startups.csv`
- `outputs/products.csv`
- `outputs/research_papers.csv`
- `outputs/jobs.csv`
- `outputs/news.csv`
- `outputs/entity_mapping_log.csv`
- `outputs/frontieratlas_output.xlsx`
- `architecture.pdf`

## Optional LLM keys

Without keys the pipeline still runs deterministic extraction and provenance-safe normalization.

With Gemini/Groq keys, raw article/job text can be passed through the fallback orchestrator. The LLM is instructed to return JSON only and never to fabricate facts.

Gemini uses Google's current Python SDK pattern; Groq exposes an OpenAI-compatible chat-completions API.

## Scale design

The collectors are stateless and asynchronous. At larger scale, run multiple workers against a shared queue, PostgreSQL/Redis for crawl state, object storage for raw HTML, and a graph database for entity relationships. No collector code needs to change; only worker count/queue/storage capacity changes.

## Anti-bot strategy

Do not attempt to defeat CAPTCHA/Cloudflare controls. Prefer official APIs/RSS feeds, obey robots.txt/terms, use Playwright only for permitted JS-rendered pages, and route blocked sources into a source-health queue for later/manual handling.

## Sources used

Startups:
- Public YC company dataset derived from the YC directory: https://yc-oss.github.io/api/companies/all.json

Research:
- ArXiv API: https://export.arxiv.org/api/query
- GitHub REST API: https://api.github.com/

News RSS:
- TechCrunch AI
- VentureBeat
- Ars Technica AI
- Google AI Blog
- Google DeepMind

Jobs:
- Remote OK
- Remotive
- Jobicy
- Arbeitnow
- Himalayas

The code stores the original source URL for every output record.
