#!/usr/bin/env python3
"""
TrustMRR Championship Scraper - Main CLI
Scrapes startup data from TrustMRR's championship page
"""

import argparse
import logging
import sys
from pathlib import Path

from scraper.country_scraper import run_stage_1
from scraper.startup_url_scraper import run_stage_2
from scraper.startup_detail_scraper import run_stage_3
from scraper.exporter import run_exporter

logger = logging.getLogger(__name__)


def setup_logging(verbose: bool = False):
    """Configure logging level"""
    level = logging.DEBUG if verbose else logging.INFO
    logging.getLogger('scraper').setLevel(level)


def run_all_stages(delay: float = 1.5, verbose: bool = False):
    """Run all scraping stages sequentially"""
    setup_logging(verbose)
    
    print("\n" + "="*60)
    print("TrustMRR Championship Scraper")
    print("="*60 + "\n")
    
    # Stage 1: Countries
    print("STAGE 1: Scraping countries...")
    print("-" * 60)
    countries = run_stage_1(delay=delay)
    if not countries:
        print("❌ Stage 1 failed: No countries found")
        return False
    print(f"✓ Stage 1 complete: {len(countries)} countries found\n")
    
    # Stage 2: Startup URLs
    print("STAGE 2: Scraping startup URLs...")
    print("-" * 60)
    startup_urls = run_stage_2(delay=delay)
    if not startup_urls:
        print("❌ Stage 2 failed: No startup URLs found")
        return False
    print(f"✓ Stage 2 complete: {len(startup_urls)} startup URLs found\n")
    
    # Stage 3: Detailed startup data
    print("STAGE 3: Scraping detailed startup data...")
    print("-" * 60)
    startups = run_stage_3(delay=delay)
    if not startups:
        print("❌ Stage 3 failed: No startup details scraped")
        return False
    print(f"✓ Stage 3 complete: {len(startups)} startups scraped\n")
    
    # Export data
    print("EXPORTING: Creating CSV, JSON, and summary...")
    print("-" * 60)
    success = run_exporter()
    if not success:
        print("❌ Export failed")
        return False
    print("✓ Export complete\n")
    
    return True


def run_single_stage(stage: int, delay: float = 1.5, verbose: bool = False):
    """Run a single scraping stage"""
    setup_logging(verbose)
    
    print(f"\nRunning Stage {stage}...")
    
    if stage == 1:
        countries = run_stage_1(delay=delay)
        print(f"✓ Scraped {len(countries)} countries")
        return True
    
    elif stage == 2:
        startup_urls = run_stage_2(delay=delay)
        print(f"✓ Scraped {len(startup_urls)} startup URLs")
        return True
    
    elif stage == 3:
        startups = run_stage_3(delay=delay)
        print(f"✓ Scraped details for {len(startups)} startups")
        return True
    
    else:
        print(f"❌ Invalid stage: {stage}. Must be 1, 2, or 3.")
        return False


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Scrape startup data from TrustMRR Championship page',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run all stages
  python main.py --all
  
  # Run specific stage
  python main.py --stage 1
  
  # Set custom delay between requests
  python main.py --all --delay 2.5
  
  # Verbose output
  python main.py --all --verbose
  
  # Export only (requires data from stages 1-3)
  python main.py --export
        """
    )
    
    parser.add_argument(
        '--all',
        action='store_true',
        help='Run all stages (1, 2, 3) and export'
    )
    
    parser.add_argument(
        '--stage',
        type=int,
        choices=[1, 2, 3],
        help='Run specific stage only (1=countries, 2=startup URLs, 3=details)'
    )
    
    parser.add_argument(
        '--export',
        action='store_true',
        help='Export data to CSV and JSON (requires completed stages)'
    )
    
    parser.add_argument(
        '--delay',
        type=float,
        default=1.5,
        help='Delay between requests in seconds (default: 1.5)'
    )
    
    parser.add_argument(
        '--verbose',
        '-v',
        action='store_true',
        help='Enable verbose output'
    )
    
    args = parser.parse_args()
    
    # Validate arguments
    if not any([args.all, args.stage, args.export]):
        parser.print_help()
        print("\n❌ Error: Must specify --all, --stage, or --export")
        sys.exit(1)
    
    try:
        # Run requested operation
        if args.all:
            success = run_all_stages(delay=args.delay, verbose=args.verbose)
        elif args.stage:
            success = run_single_stage(args.stage, delay=args.delay, verbose=args.verbose)
        elif args.export:
            setup_logging(args.verbose)
            success = run_exporter()
        
        if success:
            print("\n✓ Operation completed successfully!")
            sys.exit(0)
        else:
            print("\n❌ Operation failed!")
            sys.exit(1)
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user. Progress has been saved.")
        sys.exit(130)
    
    except Exception as e:
        logger.exception("Unexpected error occurred")
        print(f"\n❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

