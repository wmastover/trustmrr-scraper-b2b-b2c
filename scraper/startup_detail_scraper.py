"""Stage 3: Detailed Startup Scraper"""

import logging
import re
from typing import List, Dict, Any, Optional
from tqdm import tqdm

from scraper.utils import (
    HTTPClient, parse_html, save_json, load_json, 
    clean_text, parse_money
)

logger = logging.getLogger(__name__)


class StartupDetailScraper:
    """Scraper for extracting detailed startup information"""
    
    def __init__(self, delay: float = 1.5):
        self.client = HTTPClient(delay=delay)
    
    def scrape(self, startup_urls: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Scrape detailed information for all startups"""
        logger.info(f"Starting Stage 3: Scraping details for {len(startup_urls)} startups")
        
        all_startups_detailed = []
        
        for startup_preview in tqdm(startup_urls, desc="Scraping startup details"):
            startup_detail = self._scrape_startup(startup_preview)
            if startup_detail:
                all_startups_detailed.append(startup_detail)
        
        logger.info(f"Successfully scraped {len(all_startups_detailed)} startup details")
        
        # Save to file
        save_json(all_startups_detailed, "data/startups_detailed.json")
        
        return all_startups_detailed
    
    def _scrape_startup(self, startup_preview: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Scrape detailed information from a single startup page"""
        startup_url = startup_preview['url']
        
        response = self.client.get(startup_url)
        if not response:
            logger.error(f"Failed to fetch startup page: {startup_url}")
            return None
        
        soup = parse_html(response.text)
        if not soup:
            logger.error(f"Failed to parse startup page HTML: {startup_url}")
            return None
        
        # Extract all details
        details = self._extract_startup_details(soup, startup_preview)
        return details
    
    def _extract_startup_details(self, soup, startup_preview: Dict[str, Any]) -> Dict[str, Any]:
        """Extract detailed startup information from parsed HTML"""
        
        # Start with preview data
        details = startup_preview.copy()
        
        # Extract name (from title or heading)
        name = self._extract_name(soup)
        if name:
            details['name'] = name
        
        # Extract category/categories
        category = self._extract_category(soup)
        if category:
            details['category'] = category
        
        # Extract description
        description = self._extract_description(soup)
        if description:
            details['description'] = description
        
        # Extract website URL
        website = self._extract_website(soup)
        if website:
            details['website'] = website
        
        # Extract founder information
        founder = self._extract_founder(soup)
        if founder:
            details['founder'] = founder
        
        # Extract revenue metrics
        revenue_metrics = self._extract_revenue_metrics(soup)
        details.update(revenue_metrics)
        
        logger.debug(f"Extracted details for: {details.get('name', 'Unknown')}")
        return details
    
    def _extract_name(self, soup) -> Optional[str]:
        """Extract startup name"""
        # Try page title first
        title_tag = soup.find('title')
        if title_tag:
            title = title_tag.get_text()
            # Format: "Gumroad - $7,143,938 last 30 days | TrustMRR"
            if ' - ' in title:
                name = title.split(' - ')[0].strip()
                return name
        
        # Try h1 or h2 headings
        for tag in ['h1', 'h2']:
            heading = soup.find(tag)
            if heading:
                return clean_text(heading.get_text())
        
        return None
    
    def _extract_category(self, soup) -> Optional[str]:
        """Extract business category"""
        # Look for category links or badges
        category_link = soup.find('a', href=lambda href: href and '/category/' in href)
        if category_link:
            return clean_text(category_link.get_text())
        
        # Look for category in meta or structured data
        meta_category = soup.find('meta', {'property': 'article:section'})
        if meta_category:
            return meta_category.get('content', '').strip()
        
        return None
    
    def _extract_description(self, soup) -> Optional[str]:
        """Extract startup description"""
        # Try meta description
        meta_desc = soup.find('meta', {'name': 'description'})
        if meta_desc:
            return clean_text(meta_desc.get('content', ''))
        
        meta_og_desc = soup.find('meta', {'property': 'og:description'})
        if meta_og_desc:
            return clean_text(meta_og_desc.get('content', ''))
        
        # Look for description paragraph or div
        # This would depend on the actual HTML structure
        desc_div = soup.find('div', {'class': lambda x: x and 'description' in str(x).lower()})
        if desc_div:
            return clean_text(desc_div.get_text())
        
        return None
    
    def _extract_website(self, soup) -> Optional[str]:
        """Extract company website URL"""
        # Look for "Visit" button or external links
        visit_link = soup.find('a', text=lambda t: t and 'visit' in str(t).lower())
        if visit_link:
            href = visit_link.get('href', '')
            # Filter out internal links
            if href and not href.startswith('/') and 'trustmrr.com' not in href:
                return href
        
        # Look for external links that aren't social media
        social_domains = ['twitter.com', 'facebook.com', 'linkedin.com', 'instagram.com', 'x.com']
        all_links = soup.find_all('a', href=True)
        
        for link in all_links:
            href = link.get('href', '')
            # Check if it's an external link
            if href.startswith('http') and 'trustmrr.com' not in href:
                # Skip social media links
                if not any(domain in href for domain in social_domains):
                    return href
        
        return None
    
    def _extract_founder(self, soup) -> Optional[str]:
        """Extract founder information"""
        # Look for founder mentions
        founder_patterns = ['founder', 'creator', 'made by', 'built by', 'by @']
        
        text_content = soup.get_text().lower()
        
        for pattern in founder_patterns:
            if pattern in text_content:
                # Try to find the specific element
                founder_elem = soup.find(text=lambda t: t and pattern in str(t).lower())
                if founder_elem:
                    # Get parent or sibling that might contain the name
                    parent = founder_elem.find_parent()
                    if parent:
                        text = clean_text(parent.get_text())
                        # Try to extract just the name part
                        if '@' in text:
                            parts = text.split('@')
                            if len(parts) > 1:
                                return '@' + parts[1].split()[0]
                        return text
        
        return None
    
    def _extract_revenue_metrics(self, soup) -> Dict[str, Any]:
        """Extract revenue metrics (Total Revenue, MRR, etc.)"""
        metrics = {
            'total_revenue': 0.0,
            'total_revenue_formatted': '',
            'mrr': 0.0,
            'mrr_formatted': '',
            'revenue_period': '',
            'revenue_metrics': []
        }
        
        # Look for revenue information in the page
        # The title often contains recent revenue: "Gumroad - $7,143,938 last 30 days"
        title_tag = soup.find('title')
        if title_tag:
            title = title_tag.get_text()
            # Extract revenue from title
            money_match = re.search(r'\$[\d,]+', title)
            if money_match:
                revenue_str = money_match.group()
                metrics['total_revenue'] = parse_money(revenue_str)
                metrics['total_revenue_formatted'] = revenue_str
                
                # Extract period info
                if 'last 30 days' in title.lower():
                    metrics['revenue_period'] = 'last_30_days'
                elif 'last month' in title.lower():
                    metrics['revenue_period'] = 'last_month'
                elif 'last year' in title.lower():
                    metrics['revenue_period'] = 'last_year'
        
        # Look for MRR specifically
        text_content = soup.get_text()
        
        # Try to find MRR mentions
        if 'MRR' in text_content or 'mrr' in text_content.lower():
            # Look for patterns like "$X,XXX MRR" or "MRR: $X,XXX"
            mrr_match = re.search(r'\$[\d,]+\s*(?:MRR|mrr)', text_content, re.IGNORECASE)
            if not mrr_match:
                mrr_match = re.search(r'(?:MRR|mrr)\s*:?\s*\$[\d,]+', text_content, re.IGNORECASE)
            
            if mrr_match:
                mrr_text = mrr_match.group()
                money_match = re.search(r'\$[\d,]+', mrr_text)
                if money_match:
                    mrr_str = money_match.group()
                    metrics['mrr'] = parse_money(mrr_str)
                    metrics['mrr_formatted'] = mrr_str
        
        # Look for any revenue metrics in dropdown or display
        # TrustMRR might have revenue metrics in specific elements
        revenue_elements = soup.find_all(text=lambda t: t and '$' in str(t))
        for elem in revenue_elements:
            text = clean_text(elem)
            if text and '$' in text:
                metrics['revenue_metrics'].append(text)
        
        return metrics


def run_stage_3(delay: float = 1.5, startup_urls_file: str = "data/startup_urls.json") -> List[Dict[str, Any]]:
    """Run Stage 3: Detailed startup scraper"""
    # Load startup URLs from Stage 2
    startup_urls = load_json(startup_urls_file)
    if not startup_urls:
        logger.error("No startup URLs found. Please run Stage 2 first.")
        return []
    
    scraper = StartupDetailScraper(delay=delay)
    return scraper.scrape(startup_urls)


if __name__ == "__main__":
    # Run as standalone script
    startups = run_stage_3()
    print(f"\nScraped details for {len(startups)} startups")
    print("Results saved to data/startups_detailed.json")

