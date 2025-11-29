"""Stage 2: Startup URL Scraper"""

import logging
from typing import List, Dict, Any
from tqdm import tqdm

from scraper.utils import (
    HTTPClient, parse_html, save_json, load_json, 
    clean_text, parse_money, extract_slug_from_url
)

logger = logging.getLogger(__name__)

BASE_URL = "https://trustmrr.com"


class StartupURLScraper:
    """Scraper for extracting startup URLs from country pages"""
    
    def __init__(self, delay: float = 1.5):
        self.client = HTTPClient(delay=delay)
    
    def scrape(self, countries: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Scrape startup URLs from all country pages"""
        logger.info(f"Starting Stage 2: Scraping startup URLs from {len(countries)} countries")
        
        all_startups = []
        
        for country in tqdm(countries, desc="Scraping countries"):
            country_startups = self._scrape_country(country)
            all_startups.extend(country_startups)
            logger.info(f"Found {len(country_startups)} startups in {country['name']}")
        
        logger.info(f"Total startups found: {len(all_startups)}")
        
        # Save to file
        save_json(all_startups, "data/startup_urls.json")
        
        return all_startups
    
    def _scrape_country(self, country: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Scrape all startup URLs from a single country page"""
        country_url = country['url']
        
        response = self.client.get(country_url)
        if not response:
            logger.error(f"Failed to fetch country page: {country_url}")
            return []
        
        soup = parse_html(response.text)
        if not soup:
            logger.error(f"Failed to parse country page HTML: {country_url}")
            return []
        
        startups = self._extract_startups(soup, country)
        return startups
    
    def _extract_startups(self, soup, country: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract startup data from parsed country page HTML"""
        startups = []
        
        # Find all startup links - they have pattern /startup/{slug}
        startup_links = soup.find_all('a', href=lambda href: href and '/startup/' in href)
        
        seen_slugs = set()
        
        for link in startup_links:
            try:
                # Get startup URL and slug
                startup_url = link.get('href', '')
                if not startup_url or '/startup/' not in startup_url:
                    continue
                
                startup_slug = extract_slug_from_url(startup_url, '/startup/')
                
                # Skip duplicates
                if startup_slug in seen_slugs:
                    continue
                seen_slugs.add(startup_slug)
                
                # Get basic info visible on country page
                startup_name = clean_text(link.get_text())
                
                # Try to find revenue info in parent container
                parent = link.find_parent()
                revenue_text = ""
                percentage = ""
                
                if parent:
                    text_content = parent.get_text()
                    
                    # Look for revenue with $ sign
                    if '$' in text_content:
                        parts = text_content.split('$')
                        for part in parts[1:]:
                            revenue_part = part.split()[0]
                            if revenue_part:
                                revenue_text = '$' + revenue_part
                                break
                    
                    # Look for percentage
                    if '%' in text_content:
                        parts = text_content.split('%')
                        if parts:
                            # Get the number before %
                            pre_percent = parts[0].split()[-1]
                            percentage = pre_percent + '%'
                
                startup_data = {
                    'name': startup_name,
                    'slug': startup_slug,
                    'url': f"{BASE_URL}{startup_url}",
                    'country_name': country['name'],
                    'country_code': country['code'],
                    'preview_revenue': parse_money(revenue_text),
                    'preview_revenue_formatted': revenue_text,
                    'preview_percentage': percentage
                }
                
                startups.append(startup_data)
                logger.debug(f"Extracted startup: {startup_name} ({startup_slug})")
            
            except Exception as e:
                logger.warning(f"Failed to extract startup from link: {e}")
                continue
        
        return startups


def run_stage_2(delay: float = 1.5, countries_file: str = "data/countries.json") -> List[Dict[str, Any]]:
    """Run Stage 2: Startup URL scraper"""
    # Load countries from Stage 1
    countries = load_json(countries_file)
    if not countries:
        logger.error("No countries found. Please run Stage 1 first.")
        return []
    
    scraper = StartupURLScraper(delay=delay)
    return scraper.scrape(countries)


if __name__ == "__main__":
    # Run as standalone script
    startups = run_stage_2()
    print(f"\nScraped {len(startups)} startup URLs")
    print("Results saved to data/startup_urls.json")

