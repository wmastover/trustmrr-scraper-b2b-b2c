"""Stage 1: Country URL Scraper"""

import logging
from typing import List, Dict, Any

from scraper.utils import HTTPClient, parse_html, save_json, clean_text, parse_money, extract_slug_from_url

logger = logging.getLogger(__name__)

BASE_URL = "https://trustmrr.com"
CHAMPIONSHIP_URL = f"{BASE_URL}/championship"


class CountryScraper:
    """Scraper for extracting country information from championship page"""
    
    def __init__(self, delay: float = 1.5):
        self.client = HTTPClient(delay=delay)
    
    def scrape(self) -> List[Dict[str, Any]]:
        """Scrape all countries from championship page"""
        logger.info("Starting Stage 1: Scraping countries from championship page")
        
        response = self.client.get(CHAMPIONSHIP_URL)
        if not response:
            logger.error("Failed to fetch championship page")
            return []
        
        soup = parse_html(response.text)
        if not soup:
            logger.error("Failed to parse championship page HTML")
            return []
        
        countries = self._extract_countries(soup)
        logger.info(f"Found {len(countries)} countries")
        
        # Save to file
        save_json(countries, "data/countries.json")
        
        return countries
    
    def _extract_countries(self, soup) -> List[Dict[str, Any]]:
        """Extract country data from parsed HTML"""
        countries = []
        
        # Find all country links - they have pattern /country/{code}
        country_links = soup.find_all('a', href=lambda href: href and '/country/' in href)
        
        seen_codes = set()
        
        for link in country_links:
            try:
                # Get country URL and code
                country_url = link.get('href', '')
                if not country_url or '/country/' not in country_url:
                    continue
                
                country_code = extract_slug_from_url(country_url, '/country/')
                
                # Skip duplicates
                if country_code in seen_codes:
                    continue
                seen_codes.add(country_code)
                
                # Get country name - look for text that contains country name and revenue
                # The format is usually: "CountryName $amount"
                link_text = clean_text(link.get_text())
                
                # Parse country name and revenue from link text
                country_name = ""
                revenue_text = ""
                
                if '$' in link_text:
                    # Split by $ to separate name and revenue
                    parts = link_text.split('$')
                    country_name = clean_text(parts[0])
                    if len(parts) > 1:
                        # Extract just the revenue number
                        revenue_part = parts[1].split()[0] if parts[1].split() else ""
                        revenue_text = f"${revenue_part}" if revenue_part else ""
                else:
                    country_name = link_text
                
                # If country name is just a number (rank), look for img alt text or nearby text
                if country_name.isdigit():
                    # Look for flag image with alt text
                    img = link.find('img')
                    if img and img.get('alt'):
                        country_name = img.get('alt')
                    elif img and img.get('name'):
                        country_name = img.get('name')
                
                # Try to find revenue and startup count from the from the web search results
                # Based on the structure: "United States244 startups$996,264,678"
                parent = link.find_parent()
                startup_count = 0
                
                if parent:
                    text_content = parent.get_text()
                    
                    # Extract revenue if not already found
                    if not revenue_text and '$' in text_content:
                        import re
                        revenue_match = re.search(r'\$[\d,]+', text_content)
                        if revenue_match:
                            revenue_text = revenue_match.group()
                    
                    # Extract startup count
                    if 'startup' in text_content.lower():
                        import re
                        count_match = re.search(r'(\d+)\s*startup', text_content, re.IGNORECASE)
                        if count_match:
                            startup_count = int(count_match.group(1))
                
                country_data = {
                    'name': country_name,
                    'code': country_code,
                    'url': f"{BASE_URL}{country_url}",
                    'total_revenue': parse_money(revenue_text),
                    'total_revenue_formatted': revenue_text,
                    'startup_count': startup_count
                }
                
                countries.append(country_data)
                logger.debug(f"Extracted country: {country_name} ({country_code})")
            
            except Exception as e:
                logger.warning(f"Failed to extract country from link: {e}")
                continue
        
        return countries


def run_stage_1(delay: float = 1.5) -> List[Dict[str, Any]]:
    """Run Stage 1: Country scraper"""
    scraper = CountryScraper(delay=delay)
    return scraper.scrape()


if __name__ == "__main__":
    # Run as standalone script
    countries = run_stage_1()
    print(f"\nScraped {len(countries)} countries")
    print("Results saved to data/countries.json")

