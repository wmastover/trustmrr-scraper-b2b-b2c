# TrustMRR Championship Scraper

A comprehensive web scraper for extracting startup data from TrustMRR's championship page.

## Features

- Scrapes all countries and their startups from TrustMRR
- Extracts detailed startup information: name, revenue, MRR, website, category, etc.
- **NEW**: AI-powered B2B/B2C classification using OpenAI
- Exports data to both JSON and CSV formats
- Rate limiting and error handling built-in
- Resume capability for interrupted scrapes

## Installation

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Scraping Data

```bash
# Run full scraper (all stages)
python main.py --all

# Run specific stage
python main.py --stage 1  # Countries only
python main.py --stage 2  # Startup URLs only
python main.py --stage 3  # Detailed startup data

# Set custom rate limit (seconds between requests)
python main.py --all --delay 2.5

# Verbose mode
python main.py --all --verbose
```

### B2B/B2C Classification

```bash
# Set your OpenAI API key
export OPENAI_API_KEY='your-api-key-here'

# Run classification on all startups
python classify_b2b_b2c.py

# Test on a small sample first
python test_classifier.py
```

The classifier:
- Uses GPT-4o-mini to classify each startup as B2B, B2C, or B2B/B2C
- Automatically resumes if interrupted
- Saves progress every 10 startups
- Outputs to `data/startups_detailed_classified.json`

## Output Files

- `output/startups.csv` - All startups in CSV format
- `output/startups.json` - All startups in JSON format
- `output/summary.json` - Summary statistics
- `data/countries.json` - List of all countries
- `data/startup_urls.json` - All startup URLs
- `data/startups_detailed.json` - Detailed startup data
- `data/startups_detailed_classified.json` - Startups with B2B/B2C classification

## Architecture

The scraper works in three stages:

1. **Stage 1**: Scrape championship page for country URLs
2. **Stage 2**: Scrape each country page for startup URLs
3. **Stage 3**: Scrape each startup page for detailed information

## Notes

- The scraper includes polite rate limiting (default 1.5s between requests)
- All progress is saved and can be resumed if interrupted
- Errors are logged to `scraper.log`

