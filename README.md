# Administratiekantoor Crawler 🕷️

This project scrapes company data from [administratiekantoor-info.nl](https://www.administratiekantoor-info.nl/azindex.php) using two approaches:
- `scrapy_version/`: Uses Scrapy framework
- `asyncio_version/`: Uses asyncio + aiohttp + BeautifulSoup

## 📦 Features
- Extracts company name, address, website, and number of workers
- Saves results to CSV
- Logs progress and timing
- Uses concurrency for fast scraping

## 🚀 Setup Instructions

```bash
git clone https://github.com/YOUR_USERNAME/administratiekantoor-crawler.git
cd administratiekantoor-crawler
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

## 🚀 How to Run

## Asyncio Version
python asyncio_version/async_crawler.py

## Scrapy Version
scrapy runspider scrapy_version/companies_spider.py


## Results are saved to:
companies_scrapped.csv

License:: This project is licensed under the MIT License.

🙌 Author
Sandeep — Software Engineer & Analyst passionate about automation and data pipelines.

---



