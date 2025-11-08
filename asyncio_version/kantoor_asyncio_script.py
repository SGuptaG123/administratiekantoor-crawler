import asyncio
import aiohttp
import csv
import logging
import time
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE_URL = "https://www.administratiekantoor-info.nl"
START_URL = f"{BASE_URL}/azindex.php"
HEADERS = {"User-Agent": "Mozilla/5.0"}

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

class AsyncCompanyCrawler:
    def __init__(self):
        self.company_links = []
        self.results = []
        self.counter = 0

    async def fetch(self, session, url):
        async with session.get(url) as response:
            return await response.text()

    async def collect_company_links(self, session):
        logging.info("Phase 1: Collecting company links...")
        html = await self.fetch(session, START_URL)
        soup = BeautifulSoup(html, "html.parser")
        for a_tag in soup.select("div.col-md-6.col-sm-12.title-line-height a"):
            name = a_tag.get_text(strip=True)
            href = a_tag.get("href")
            if name and href:
                full_url = urljoin(BASE_URL, href)
                self.company_links.append({"name": name, "url": full_url})
        logging.info(f"Collected {len(self.company_links)} company links.")

    async def parse_company(self, session, company):
        try:
            html = await self.fetch(session, company["url"])
            soup = BeautifulSoup(html, "html.parser")

            company_name = soup.select_one("h1")
            company_name = company_name.get_text(strip=True) if company_name else "Not found"

            address_tag = soup.select("div.font-medium.text-info.text-truncate")
            if address_tag:
                raw_texts = [t.get_text(strip=True) for t in address_tag]
                address = ", ".join(dict.fromkeys(filter(None, raw_texts)))
            else:
                address = "Not found"

            website = ""
            for ins in soup.select("ins"):
                text = ins.get_text(strip=True)
                if text.startswith("www."):
                    website = text
                    break

            num_workers = ""
            for item in soup.select("div.service-list__item"):
                text = item.get_text(strip=True).lower()
                if "medewerker" in text:
                    num_workers = item.get_text(strip=True)
                    break

            self.counter += 1
            logging.info(f"[{self.counter}] Scraped: {company_name}")

            self.results.append({
                "Company Name": company_name,
                "Address": address,
                "Website": website,
                "Number of workers": num_workers,
                "URL": company["url"]
            })
        except Exception as e:
            logging.error(f"Error scraping {company['url']}: {e}")

    async def run(self):
        start_time = time.time()
        logging.info("Crawler started.")

        connector = aiohttp.TCPConnector(limit=64)
        async with aiohttp.ClientSession(headers=HEADERS, connector=connector) as session:
            await self.collect_company_links(session)
            tasks = [self.parse_company(session, company) for company in self.company_links]
            await asyncio.gather(*tasks)

        self.save_to_csv()
        total_time = time.time() - start_time
        logging.info(f"Crawler finished. Total companies: {self.counter}")
        logging.info(f"Total time taken: {total_time:.2f} seconds")

    def save_to_csv(self):
        keys = ["Company Name", "Address", "Website", "Number of workers", "URL"]
        with open("companies_scrapped.csv", "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(self.results)

if __name__ == "__main__":
    asyncio.run(AsyncCompanyCrawler().run())