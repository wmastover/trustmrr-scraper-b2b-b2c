"""Shared utilities for the scraper"""

import time
import json
import logging
from typing import Optional, Dict, Any
from pathlib import Path

import requests
from bs4 import BeautifulSoup


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class HTTPClient:
    """HTTP client with retry logic and rate limiting"""
    
    def __init__(self, delay: float = 1.5, max_retries: int = 3):
        self.delay = delay
        self.max_retries = max_retries
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
    
    def get(self, url: str) -> Optional[requests.Response]:
        """Fetch URL with retry logic"""
        for attempt in range(self.max_retries):
            try:
                logger.debug(f"Fetching {url} (attempt {attempt + 1}/{self.max_retries})")
                response = self.session.get(url, timeout=30)
                response.raise_for_status()
                
                # Rate limiting
                if self.delay > 0:
                    time.sleep(self.delay)
                
                return response
            
            except requests.exceptions.RequestException as e:
                logger.warning(f"Request failed for {url}: {e}")
                if attempt < self.max_retries - 1:
                    wait_time = (2 ** attempt) * self.delay
                    logger.info(f"Retrying in {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    logger.error(f"Failed to fetch {url} after {self.max_retries} attempts")
                    return None
        
        return None


def parse_html(html_content: str) -> Optional[BeautifulSoup]:
    """Parse HTML content with BeautifulSoup"""
    try:
        return BeautifulSoup(html_content, 'lxml')
    except Exception as e:
        logger.error(f"Failed to parse HTML: {e}")
        return None


def save_json(data: Any, filepath: str) -> bool:
    """Save data to JSON file"""
    try:
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Saved data to {filepath}")
        return True
    
    except Exception as e:
        logger.error(f"Failed to save JSON to {filepath}: {e}")
        return False


def load_json(filepath: str) -> Optional[Any]:
    """Load data from JSON file"""
    try:
        if not Path(filepath).exists():
            logger.warning(f"File not found: {filepath}")
            return None
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        logger.info(f"Loaded data from {filepath}")
        return data
    
    except Exception as e:
        logger.error(f"Failed to load JSON from {filepath}: {e}")
        return None


def clean_text(text: Optional[str]) -> str:
    """Clean and normalize text"""
    if not text:
        return ""
    return " ".join(text.strip().split())


def parse_money(money_str: Optional[str]) -> float:
    """Parse money string to float (e.g., '$7,143,938' -> 7143938.0)"""
    if not money_str:
        return 0.0
    
    try:
        import re
        # Extract just the numeric part with commas
        match = re.search(r'\$?([\d,]+)', money_str)
        if match:
            cleaned = match.group(1).replace(',', '')
            return float(cleaned)
        return 0.0
    except (ValueError, AttributeError) as e:
        logger.warning(f"Failed to parse money value: {money_str}")
        return 0.0


def extract_slug_from_url(url: str, prefix: str) -> str:
    """Extract slug from URL (e.g., '/country/us' -> 'us')"""
    if prefix in url:
        return url.split(prefix)[-1].strip('/')
    return url

