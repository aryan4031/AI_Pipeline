import asyncio
import logging
import json
import time
from pathlib import Path

import pandas as pd

from .config import CONCURRENCY
from .http import AsyncHTTP
from .startups import collect_startups
from .products import collect_products
from .research import collect_research
from .fresh_feeds import collect_news, collect_jobs
from .architecture import make_architecture_pdf

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

OUT = Path("outputs")
OUT.mkdir(exist_ok=True)


async def run_pipeline():

    start_time = time.time()

    async with AsyncHTTP(concurrency=CONCURRENCY) as http:

        logging.info("========== FrontierAtlas Pipeline ==========")

        logging.info("Step 1/5 : Collecting Startups")

        startups, maps1 = await collect_startups(http)

        logging.info("Collected %s startups", len(startups))

        logging.info("Step 2/5 : Collecting Products")

        products, maps2 = await collect_products(http)

        logging.info("Collected %s products", len(products))

        logging.info("Step 3/5 : Collecting Research Papers")

        papers = await collect_research(http)

        logging.info("Collected %s research papers", len(papers))

        logging.info("Step 4/5 : Collecting News & Jobs")

        news, jobs = await asyncio.gather(
            collect_news(http),
            collect_jobs(http)
        )

        logging.info("Collected %s news", len(news))
        logging.info("Collected %s jobs", len(jobs))

        mapping = maps1 + maps2

        datasets = {
            "startups": startups,
            "products": products,
            "research_papers": papers,
            "jobs": jobs,
            "news": news,
            "entity_mapping_log": mapping,
        }

        logging.info("Writing CSV / JSON / Excel outputs")

        for name, rows in datasets.items():

            df = pd.DataFrame(rows)

            df.to_csv(
                OUT / f"{name}.csv",
                index=False,
                encoding="utf-8"
            )

            with open(
                OUT / f"{name}.json",
                "w",
                encoding="utf-8"
            ) as f:

                json.dump(
                    rows,
                    f,
                    indent=2,
                    ensure_ascii=False
                )

        with pd.ExcelWriter(
            OUT / "frontieratlas_output.xlsx",
            engine="openpyxl"
        ) as writer:

            pd.DataFrame(startups).to_excel(
                writer,
                sheet_name="Startups",
                index=False
            )

            pd.DataFrame(products).to_excel(
                writer,
                sheet_name="Products",
                index=False
            )

            pd.DataFrame(papers).to_excel(
                writer,
                sheet_name="Research Papers",
                index=False
            )

            pd.DataFrame(jobs).to_excel(
                writer,
                sheet_name="Jobs",
                index=False
            )

            pd.DataFrame(news).to_excel(
                writer,
                sheet_name="News",
                index=False
            )

            pd.DataFrame(mapping).to_excel(
                writer,
                sheet_name="Entity Mapping Log",
                index=False
            )

    logging.info("Generating Architecture PDF")

    make_architecture_pdf("architecture.pdf")

    elapsed = time.time() - start_time

    logging.info("===================================")
    logging.info("Pipeline Finished Successfully")
    logging.info("Startups : %s", len(startups))
    logging.info("Products : %s", len(products))
    logging.info("Research : %s", len(papers))
    logging.info("Jobs     : %s", len(jobs))
    logging.info("News     : %s", len(news))
    logging.info("Time     : %.2f seconds", elapsed)
    logging.info("Outputs  : outputs/")
    logging.info("===================================")

    print("\nDONE")
    print("Excel : outputs/frontieratlas_output.xlsx")
    print("CSV   : outputs/*.csv")
    print("JSON  : outputs/*.json")
    print("Architecture PDF : architecture.pdf")


if __name__ == "__main__":
    asyncio.run(run_pipeline())