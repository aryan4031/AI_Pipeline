import asyncio
from src.config import GITHUB_TOKEN
from src.http import AsyncHTTP


async def test():
    repo = "huggingface/transformers"

    async with AsyncHTTP() as http:
        data, headers = await http.get(
            f"https://api.github.com/repos/{repo}",
            headers={
                "Authorization": f"Bearer {GITHUB_TOKEN}",
                "Accept": "application/vnd.github+json",
            },
        )

        import json
        repo_data = json.loads(data)

        print("Repository:", repo_data["full_name"])
        print("GitHub stars:", repo_data["stargazers_count"])
        print("GitHub URL:", repo_data["html_url"])


asyncio.run(test())