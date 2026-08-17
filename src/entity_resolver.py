import re
import unicodedata
from difflib import get_close_matches

SEED_ALIASES = {
    "openai": "OpenAI",
    "open ai": "OpenAI",
    "openai inc": "OpenAI",

    "anthropic": "Anthropic",

    "google deepmind": "Google DeepMind",
    "deepmind": "Google DeepMind",

    "microsoft": "Microsoft",

    "meta ai": "Meta",
    "meta platforms": "Meta",
    "meta": "Meta",

    "hugging face": "Hugging Face",

    "perplexity": "Perplexity",

    "x ai": "xAI",
    "xai": "xAI",

    "mistral": "Mistral AI",
    "mistral ai": "Mistral AI",

    "cohere": "Cohere",

    "stability ai": "Stability AI",

    "runway": "Runway",

    "midjourney": "Midjourney",
}


def normalize_name(name: str) -> str:
    s = unicodedata.normalize("NFKC", name or "")
    s = s.lower()

    s = re.sub(
        r"\b(incorporated|inc|corp|corporation|llc|ltd|limited|company|co)\b",
        "",
        s,
    )

    s = re.sub(r"[^a-z0-9]+", " ", s)
    s = re.sub(r"\s+", " ", s)

    return s.strip()


def canonicalize(name: str):
    if not name:
        return ""

    raw = normalize_name(name)

    if raw in SEED_ALIASES:
        return SEED_ALIASES[raw]

    matches = get_close_matches(raw, SEED_ALIASES.keys(), n=1, cutoff=0.90)

    if matches:
        return SEED_ALIASES[matches[0]]

    return name.strip()


def mapping_row(raw, canonical, source_url, method="normalized_exact"):

    if normalize_name(raw) != normalize_name(canonical):
        method = "fuzzy_match"

    return {
        "raw_name": raw,
        "canonical_name": canonical,
        "source_url": source_url,
        "method": method,
    }