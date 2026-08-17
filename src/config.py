import os
from dotenv import load_dotenv

load_dotenv()

STARTUP_LIMIT = int(os.getenv("STARTUP_LIMIT", "1000"))
PRODUCT_LIMIT = int(os.getenv("PRODUCT_LIMIT", "1000"))
PAPER_LIMIT = int(os.getenv("PAPER_LIMIT", "1000"))
NEWS_HOURS = int(os.getenv("NEWS_HOURS", "24"))
JOB_HOURS = int(os.getenv("JOB_HOURS", "24"))
CONCURRENCY = int(os.getenv("CONCURRENCY", "12"))
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
PRODUCTHUNT_TOKEN = os.getenv("PRODUCTHUNT_TOKEN", "")
