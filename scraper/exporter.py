"""Data Export Module"""

import logging
from typing import List, Dict, Any
from pathlib import Path
import json

import pandas as pd

from scraper.utils import load_json, save_json

logger = logging.getLogger(__name__)


class DataExporter:
    """Export scraped data to various formats"""
    
    def __init__(self, output_dir: str = "output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def export_all(self, startups_file: str = "data/startups_detailed.json") -> bool:
        """Export data to all formats"""
        logger.info("Starting data export")
        
        # Load startup data
        startups = load_json(startups_file)
        if not startups:
            logger.error("No startup data found to export")
            return False
        
        logger.info(f"Exporting data for {len(startups)} startups")
        
        # Export to JSON
        self.export_json(startups)
        
        # Export to CSV
        self.export_csv(startups)
        
        # Create summary
        self.create_summary(startups)
        
        logger.info("Export completed successfully")
        return True
    
    def export_json(self, startups: List[Dict[str, Any]]) -> None:
        """Export to JSON format"""
        output_file = self.output_dir / "startups.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(startups, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Exported JSON to {output_file}")
    
    def export_csv(self, startups: List[Dict[str, Any]]) -> None:
        """Export to CSV format"""
        output_file = self.output_dir / "startups.csv"
        
        # Flatten the data for CSV
        flattened_data = []
        
        for startup in startups:
            flat_startup = {
                'name': startup.get('name', ''),
                'slug': startup.get('slug', ''),
                'url': startup.get('url', ''),
                'website': startup.get('website', ''),
                'country_name': startup.get('country_name', ''),
                'country_code': startup.get('country_code', ''),
                'category': startup.get('category', ''),
                'description': startup.get('description', ''),
                'founder': startup.get('founder', ''),
                'total_revenue': startup.get('total_revenue', 0),
                'total_revenue_formatted': startup.get('total_revenue_formatted', ''),
                'mrr': startup.get('mrr', 0),
                'mrr_formatted': startup.get('mrr_formatted', ''),
                'revenue_period': startup.get('revenue_period', ''),
                'preview_revenue': startup.get('preview_revenue', 0),
                'preview_percentage': startup.get('preview_percentage', '')
            }
            flattened_data.append(flat_startup)
        
        # Create DataFrame and export
        df = pd.DataFrame(flattened_data)
        
        # Sort by total revenue descending
        df = df.sort_values('total_revenue', ascending=False)
        
        df.to_csv(output_file, index=False, encoding='utf-8')
        logger.info(f"Exported CSV to {output_file}")
    
    def create_summary(self, startups: List[Dict[str, Any]]) -> None:
        """Create summary statistics"""
        output_file = self.output_dir / "summary.json"
        
        # Calculate statistics
        total_startups = len(startups)
        
        # Revenue statistics
        total_revenue = sum(s.get('total_revenue', 0) for s in startups)
        total_mrr = sum(s.get('mrr', 0) for s in startups)
        
        # Group by country
        by_country = {}
        for startup in startups:
            country = startup.get('country_name', 'Unknown')
            if country not in by_country:
                by_country[country] = {
                    'count': 0,
                    'total_revenue': 0,
                    'total_mrr': 0
                }
            by_country[country]['count'] += 1
            by_country[country]['total_revenue'] += startup.get('total_revenue', 0)
            by_country[country]['total_mrr'] += startup.get('mrr', 0)
        
        # Group by category
        by_category = {}
        for startup in startups:
            category = startup.get('category', 'Uncategorized')
            if category not in by_category:
                by_category[category] = {
                    'count': 0,
                    'total_revenue': 0
                }
            by_category[category]['count'] += 1
            by_category[category]['total_revenue'] += startup.get('total_revenue', 0)
        
        # Top startups by revenue
        sorted_by_revenue = sorted(
            startups, 
            key=lambda x: x.get('total_revenue', 0), 
            reverse=True
        )
        
        top_10 = [
            {
                'name': s.get('name', ''),
                'country': s.get('country_name', ''),
                'total_revenue': s.get('total_revenue', 0),
                'total_revenue_formatted': s.get('total_revenue_formatted', ''),
                'website': s.get('website', '')
            }
            for s in sorted_by_revenue[:10]
        ]
        
        # Startups with website
        startups_with_website = sum(1 for s in startups if s.get('website'))
        
        summary = {
            'total_startups': total_startups,
            'total_revenue': total_revenue,
            'total_mrr': total_mrr,
            'startups_with_website': startups_with_website,
            'website_coverage_percent': round((startups_with_website / total_startups * 100), 2) if total_startups > 0 else 0,
            'countries_count': len(by_country),
            'categories_count': len(by_category),
            'by_country': by_country,
            'by_category': by_category,
            'top_10_startups': top_10
        }
        
        save_json(summary, str(output_file))
        logger.info(f"Created summary at {output_file}")
        
        # Print summary to console
        print("\n" + "="*60)
        print("SCRAPING SUMMARY")
        print("="*60)
        print(f"Total Startups: {total_startups:,}")
        print(f"Total Revenue: ${total_revenue:,.2f}")
        print(f"Total MRR: ${total_mrr:,.2f}")
        print(f"Startups with Website: {startups_with_website} ({summary['website_coverage_percent']}%)")
        print(f"Countries: {len(by_country)}")
        print(f"Categories: {len(by_category)}")
        print("\nTop 10 Startups by Revenue:")
        for i, startup in enumerate(top_10, 1):
            print(f"  {i}. {startup['name']} ({startup['country']}) - {startup['total_revenue_formatted']}")
        print("="*60 + "\n")


def run_exporter(startups_file: str = "data/startups_detailed.json") -> bool:
    """Run the data exporter"""
    exporter = DataExporter()
    return exporter.export_all(startups_file)


if __name__ == "__main__":
    # Run as standalone script
    success = run_exporter()
    if success:
        print("Export completed successfully!")
    else:
        print("Export failed!")

