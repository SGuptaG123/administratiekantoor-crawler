import scrapy
import logging
import time

class CompaniesSpider(scrapy.Spider):
    name = "companies"
    allowed_domains = ["www.administratiekantoor-info.nl"]
    start_urls = ["https://www.administratiekantoor-info.nl/azindex.php"]

    custom_settings = {
        'FEED_FORMAT': 'csv',
        'FEED_URI': 'companies_scrapped.csv',
        'FEED_EXPORT_ENCODING': 'utf-8-sig',
        'USER_AGENT': 'Mozilla/5.0',

        # Concurrency settings
        'CONCURRENT_REQUESTS': 32, #Increase from default 16
        'CONCURRENT_REQUESTS_PER_DOMAIN': 16,
        'CONCURRENT_REQUESTS_PER_IP': 16,

        # Reduce delay between requests
        'DOWNLOAD_DELAY': 0.25,
        'AUTOTHROTTLE_ENABLED': True,
        'AUTOTHROTTLE_START_DELAY': 0.1,
        'AUTOTHROTTLE_MAX_DELAY': 1.0,
        'AUTOTHROTTLE_TARGET_CONCURRENCY': 8.0,
        
        # Memory and Performance
        'MEMUSAGE_LIMIT_MB': 512,
        'MEMUSAGE_NOTIFY_MAIL': ['your_email@example.com'],

        'LOG_LEVEL': 'INFO'
    }


    def __init__(self, *args, **kwargs):
        super(CompaniesSpider, self).__init__(*args, **kwargs)
        self.start_time= time.time()
        self.counter = 0
        self.max_urls = 865
        self.company_links = []


    def parse(self, response):
        logging.info("Phase 1: Collecting company links...")

        for a_tag in response.css('div.col-md-6.col-sm-12.title-line-height a'):
            name = a_tag.css('::text').get()
            href = a_tag.css('::attr(href)').get()
            if name and href:
                full_url = response.urljoin(href)
                self.company_links.append({'name':name, 'url':full_url})

        logging.info(f'Collected {len(self.company_links)} company links..')

        # Phase 2: Loop through collected links
        for company in self.company_links:
            yield scrapy.Request(
                url = company['url'],
                callback=self.parse_company,
                meta={'name': company['name'], 'url':company['url']}
            )


    def parse_company(self, response):
        self.counter +=1
        name = response.meta['name']
        url = response.meta['url']

        company_name = response.css('h1::text').get(default='Not found').strip()

        address_tag = response.css('div.font-medium.text-info.text-truncate')
        if address_tag:
            raw_texts = address_tag.css('::text').getall()
            cleaned = [text.strip() for text in raw_texts if text.strip()]
            unique_lines = list(dict.fromkeys(cleaned))
            address = ", ".join(unique_lines)
        else:
            address = 'Not found'

        website = ''
        for ins in response.css('ins::text').getall():
            if ins.strip().startswith('www.'):
                website = ins.strip()
                break

        num_workers = ""
        for item in response.css('div.service-list__item'):
            text = item.css('::text').get(default='').lower()
            if 'medewerker' in text:
                num_workers = item.css('::text').get().strip()
                break

        logging.info(f"[{self.counter}] Scraped: {company_name}")

        yield {
            "Company Name": company_name,
            "Address": address,
            "Website": website,
            "Number of workers": num_workers,
            "URL": url
        }

    def closed(self, reason):
        total_time = time.time() - self.start_time
        logging.info(f"Spider closed: {reason}")
        logging.info(f"Total companies processed: {self.counter}")
        logging.info(f"Total time taken: {total_time:.2f} seconds")