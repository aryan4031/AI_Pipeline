import asyncio, random, logging
import aiohttp

log = logging.getLogger("frontieratlas")

class AsyncHTTP:
    def __init__(self, concurrency=12, timeout=30):
        self.sem = asyncio.Semaphore(concurrency)
        self.timeout = aiohttp.ClientTimeout(total=timeout)
        self.session = None

    async def __aenter__(self):
        self.session = aiohttp.ClientSession(
            timeout=self.timeout,
            headers={"User-Agent": "FrontierAtlasDemo/1.0 (research ingestion demo)"}
        )
        return self

    async def __aexit__(self, *args):
        await self.session.close()

    async def get(self, url, **kwargs):
        for attempt in range(5):
            async with self.sem:
                try:
                    async with self.session.get(url, **kwargs) as r:
                        if r.status == 429:
                            retry = r.headers.get("Retry-After")
                            delay = float(retry) if retry else min(60, 2 ** attempt + random.random())
                            log.warning("429 %s; sleeping %.1fs", url, delay)
                            await asyncio.sleep(delay)
                            continue
                        if r.status in (413,):
                            raise ValueError(f"413 Payload Too Large from {url}")
                        if r.status in (500, 502, 503, 504):
                            delay = min(30, 2 ** attempt + random.random())
                            await asyncio.sleep(delay)
                            continue
                        r.raise_for_status()
                        return await r.read(), r.headers
                except (aiohttp.ClientError, asyncio.TimeoutError) as e:
                    if attempt == 4:
                        raise
                    delay = min(30, 2 ** attempt + random.random())
                    log.warning("request retry %s: %s", url, e)
                    await asyncio.sleep(delay)
        raise RuntimeError("unreachable")
