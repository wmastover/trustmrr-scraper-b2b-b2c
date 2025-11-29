# TrustMRR Scraper - Usage Guide

## Quick Start

```bash
# 1. Activate virtual environment
source venv/bin/activate

# 2. Run the complete scraper (all stages)
python main.py --all
```

This will:
- Scrape all 68 countries from the championship page
- Extract all startup URLs from each country
- Scrape detailed data for each startup
- Export everything to CSV and JSON

## Stage-by-Stage Execution

You can run each stage independently:

```bash
# Stage 1: Scrape countries only
python main.py --stage 1

# Stage 2: Scrape startup URLs (requires Stage 1 data)
python main.py --stage 2

# Stage 3: Scrape startup details (requires Stage 2 data)
python main.py --stage 3

# Export data (requires Stage 3 data)
python main.py --export
```

## Options

### Rate Limiting

Control the delay between requests to be respectful to the server:

```bash
# Default: 1.5 seconds between requests
python main.py --all --delay 1.5

# Slower (safer): 3 seconds
python main.py --all --delay 3

# Faster (be careful): 0.5 seconds
python main.py --all --delay 0.5
```

### Verbose Output

Get detailed logging information:

```bash
python main.py --all --verbose
```

## Output Files

After running the scraper, you'll find the following files:

### Data Files (intermediate)
- `data/countries.json` - List of all 68 countries with metadata
- `data/startup_urls.json` - All startup URLs collected
- `data/startups_detailed.json` - Complete startup details

### Output Files (final)
- `output/startups.json` - All startups in JSON format
- `output/startups.csv` - All startups in CSV format (import into Excel/Google Sheets)
- `output/summary.json` - Summary statistics

### Logs
- `scraper.log` - Detailed scraping log with any errors

## Data Fields Extracted

For each startup, the scraper extracts:

- **Basic Info**
  - Name
  - Slug (URL identifier)
  - URL (TrustMRR page)
  - Website (company website)
  - Description

- **Location**
  - Country name
  - Country code

- **Business**
  - Category
  - Founder information

- **Revenue Metrics**
  - Total revenue (numeric)
  - Total revenue (formatted string)
  - MRR (Monthly Recurring Revenue)
  - MRR (formatted string)
  - Revenue period (e.g., "last_30_days")

## Estimated Run Time

With default settings (1.5s delay between requests):

- **Stage 1** (Countries): ~2-3 seconds
- **Stage 2** (Startup URLs): ~3-4 minutes (68 countries × ~1.5s each)
- **Stage 3** (Startup Details): ~1.5-3 hours (2000+ startups × ~1.5s each)
- **Export**: < 1 second

**Total:** ~2-3 hours for complete scrape

To speed up (at your own risk):
```bash
# Run with 0.5s delay (4x faster)
python main.py --all --delay 0.5
```

## Resuming After Interruption

If the scraper is interrupted:

1. The data from completed stages is saved automatically
2. Just run the next stage:

```bash
# If interrupted during Stage 2:
python main.py --stage 2

# If interrupted during Stage 3:
python main.py --stage 3
```

## Example: Analyzing the Data

### Using Python

```python
import json
import pandas as pd

# Load the CSV
df = pd.read_csv('output/startups.csv')

# Top 10 startups by revenue
print(df.nlargest(10, 'total_revenue')[['name', 'country_name', 'total_revenue_formatted']])

# Revenue by country
print(df.groupby('country_name')['total_revenue'].sum().sort_values(ascending=False))

# Most common categories
print(df['category'].value_counts())
```

### Using Excel/Google Sheets

1. Open `output/startups.csv`
2. Use pivot tables to analyze:
   - Revenue by country
   - Startups by category
   - Filter by website availability
   - Sort by MRR

## Troubleshooting

### "No countries found" Error

Run Stage 1 first:
```bash
python main.py --stage 1
```

### "No startup URLs found" Error

Ensure Stage 1 completed successfully, then run Stage 2:
```bash
python main.py --stage 2
```

### Network Errors

- Increase the delay: `--delay 3`
- Check your internet connection
- Try running individual stages separately

### Missing Data

Some startups may not have:
- Website URLs (they're optional)
- MRR data (not all startups report it)
- Complete descriptions

This is normal - the scraper extracts what's available.

## Advanced: Custom Scraping

To scrape only specific countries, edit `data/countries.json` manually:

1. Run Stage 1: `python main.py --stage 1`
2. Edit `data/countries.json` - remove countries you don't want
3. Run Stages 2-3: `python main.py --stage 2 && python main.py --stage 3`

## Support

Check `scraper.log` for detailed error messages if something goes wrong.

