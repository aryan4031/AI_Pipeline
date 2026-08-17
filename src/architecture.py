from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm

def make_architecture_pdf(path="architecture.pdf"):
    styles=getSampleStyleSheet()
    doc=SimpleDocTemplate(path,pagesize=A4,rightMargin=15*mm,leftMargin=15*mm,topMargin=12*mm,bottomMargin=12*mm)
    story=[Paragraph("GraphOne / FrontierAtlas — Production Architecture",styles["Title"])]
    sections=[
      ("1. Scale Strategy",
       "Collectors are stateless asyncio workers. A production deployment places crawl jobs in Redis/Kafka and uses PostgreSQL for crawl state and deduplication. Raw HTML/RSS/API payloads go to object storage; normalized entities go to PostgreSQL. Scaling from 1,000 to 500,000+ records requires more workers, queue partitions and storage capacity, not collector-code changes."),
      ("2. 413 and 429 Handling",
       "LLM payloads are bounded by deterministic character chunking before provider calls. The orchestrator tries Gemini first, then Groq. HTTP 429 uses Retry-After when supplied, otherwise exponential backoff plus jitter. 413 is treated as a payload-size failure and never retried unchanged. Failed records are persisted for replay."),
      ("3. Freshness and Exactly-Once Processing",
       "Each news/job item receives a deterministic key from source + canonical URL. PostgreSQL UNIQUE constraints prevent duplicate processing across crawler nodes. Publication timestamps are normalized to UTC and filtered against now minus 24 hours. A source-health table tracks last successful poll and parser failures."),
      ("4. Storage Strategy",
       "PostgreSQL is the system of record because entity schemas, uniqueness constraints, timestamps and transactional upserts are relational. Object storage keeps immutable raw payloads for audit/reprocessing. Neo4j or another graph store is appropriate for startup-product-founder-paper relationships. pgvector can support semantic similarity without introducing a second vector service for smaller deployments."),
      ("5. Anti-Bot and High-Value Sources",
       "Use official APIs and RSS whenever available. For permitted JavaScript-rendered pages, Playwright Async can render pages with bounded concurrency and caching. CAPTCHA/Cloudflare/DataDome should not be defeated; blocked sources are marked unhealthy and routed to an approved/manual or licensed-data path. This preserves compliance and pipeline resilience.")
    ]
    for h,b in sections:
        story += [Paragraph(h,styles["Heading2"]),Paragraph(b,styles["BodyText"]),Spacer(1,5)]
    table=Table([
      ["Layer","Demo","Production"],
      ["Queue","asyncio tasks","Kafka/Redis"],
      ["State","CSV/Excel","PostgreSQL"],
      ["Raw","in-memory","S3/GCS/Azure Blob"],
      ["Graph","mapping log","Neo4j / PostgreSQL graph model"],
      ["Vector","optional","pgvector"],
      ["LLM","Gemini/Groq","provider router + quotas"],
    ],colWidths=[35*mm,55*mm,85*mm])
    table.setStyle(TableStyle([("GRID",(0,0),(-1,-1),0.5,colors.grey),("BACKGROUND",(0,0),(-1,0),colors.lightgrey)]))
    story += [Spacer(1,8),table]
    doc.build(story)
