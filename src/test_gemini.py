import asyncio
from src.llm_orchestrator import _gemini

async def main():
    result = await _gemini("Reply with exactly: Gemini is working.")
    print(result)

if __name__ == "__main__":
    asyncio.run(main())