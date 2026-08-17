import asyncio, json, re, logging, os
try:
    from .config import GEMINI_API_KEY, GROQ_API_KEY
except ImportError:
    from config import GEMINI_API_KEY, GROQ_API_KEY

log = logging.getLogger("llm")

def chunk_text(text, max_chars=18000):
    text = text or ""
    if len(text) <= max_chars:
        return [text]
    # Preserve beginning + end, where title/date/metadata often live.
    head = max_chars // 2
    tail = max_chars - head
    return [text[:head] + "\n[...TRUNCATED...]\n" + text[-tail:]]

async def _gemini(prompt):
    if not GEMINI_API_KEY:
        raise RuntimeError("Gemini key not configured")
    from google import genai
    client = genai.Client(api_key=GEMINI_API_KEY)
    r = await asyncio.to_thread(
        client.models.generate_content,
        model="gemini-3.5-flash",
        contents=prompt,
    )
    return r.text

async def _groq(prompt):
    if not GROQ_API_KEY:
        raise RuntimeError("Groq key not configured")
    from groq import Groq
    client = Groq(api_key=GROQ_API_KEY)
    r = await asyncio.to_thread(
        client.chat.completions.create,
        model="llama-3.3-70b-versatile",
        messages=[{"role":"system","content":"Return valid JSON only. Never invent facts; use null for unavailable fields."},
                  {"role":"user","content":prompt}],
        temperature=0,
    )
    return r.choices[0].message.content

async def extract_json(text, schema_hint):
    chunks = chunk_text(text)
    prompt = f"""Extract only facts explicitly supported by the supplied source text.
Return JSON matching this schema:
{schema_hint}
Use null for unknown values. Do not infer or invent.
SOURCE:
{chunks[0]}"""
    for provider in (_gemini, _groq):
        try:
            raw = await provider(prompt)
            raw = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.I).strip()
            return json.loads(raw)
        except Exception as e:
            log.warning("LLM provider failed: %s", e)
    return None
