# B2B/B2C Startup Classifier Guide

## Overview

The B2B/B2C classifier uses OpenAI's GPT-4o-mini model to automatically classify each startup in your dataset as:
- **B2B** (Business-to-Business): Sells to other businesses
- **B2C** (Business-to-Consumer): Sells directly to consumers
- **B2B/B2C**: Serves both markets

## Setup

### 1. Install Dependencies

```bash
# Activate your virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install/update dependencies
pip install -r requirements.txt
```

### 2. Get OpenAI API Key

1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key (starts with `sk-`)

### 3. Add API Key to .env file

Create a `.env` file in the project root directory:

```bash
OPENAI_API_KEY=sk-your-actual-api-key-here
```

**Alternative**: You can also set it as an environment variable:

**macOS/Linux:**
```bash
export OPENAI_API_KEY='sk-your-actual-api-key-here'
```

**Windows (Command Prompt):**
```cmd
set OPENAI_API_KEY=sk-your-actual-api-key-here
```

**Windows (PowerShell):**
```powershell
$env:OPENAI_API_KEY="sk-your-actual-api-key-here"
```

**Note**: Using a `.env` file is recommended as it's more convenient and secure.

## Usage

### Test Mode (Recommended First)

Test the classifier on just 5 startups to verify everything works:

```bash
python test_classifier.py
```

This will:
- Create `data/test_sample.json` with 5 startups
- Classify them using OpenAI
- Save results to `data/test_sample_classified.json`
- Show detailed results for review

**Expected output:**
```
TESTING B2B/B2C CLASSIFIER
============================================================

Created test sample with 5 startups
  - Gumroad (E-commerce)
  - MMaidsnBlack (...)
  - ...

Starting classification...
Classifying startups: 100%|████████| 5/5 [00:15<00:00,  3.2s/startup]

DETAILED RESULTS
============================================================
Startup: Gumroad
  Category: E-commerce
  Description: Go from 0 to $1...
  Classification: B2C
  Reasoning: Platform for creators to sell to consumers
...
```

### Full Classification

Once testing looks good, run on all startups:

```bash
python classify_b2b_b2c.py
```

**Features:**
- Processes all startups in `data/startups_detailed.json`
- Shows progress bar with time estimates
- Saves progress every 10 classifications
- Can be interrupted and resumed (Ctrl+C)
- Outputs to `data/startups_detailed_classified.json`

**Example run:**
```
2025-11-28 10:30:00 - Initialized StartupClassifier with model: gpt-4o-mini
2025-11-28 10:30:01 - Loading data from data/startups_detailed.json
2025-11-28 10:30:02 - Loaded 1246 startups
2025-11-28 10:30:02 - Startups to classify: 1246/1246
2025-11-28 10:30:02 - Starting classification...

Classifying startups: 100%|████████| 1246/1246 [42:15<00:00,  2.0s/startup]

============================================================
CLASSIFICATION SUMMARY
============================================================
Total Startups: 1246
B2B: 687 (55.1%)
B2C: 459 (36.8%)
B2B/B2C: 100 (8.0%)

Results saved to: data/startups_detailed_classified.json
============================================================
```

### Resume After Interruption

If the process is interrupted (Ctrl+C, network issue, etc.), simply run it again:

```bash
python classify_b2b_b2c.py
```

The script will:
- Load the existing classified data
- Skip startups already classified
- Continue from where it left off

## Output Format

Each startup in the output file will have these new fields:

```json
{
  "name": "Gumroad",
  "slug": "gumroad",
  "description": "Go from 0 to $1",
  "category": "E-commerce",
  "website": "https://gumroad.com",
  ...existing fields...,
  
  "business_type": "B2C",
  "classification_reasoning": "Platform for individual creators to sell digital products directly to consumers",
  "classified_at": "2025-11-28T10:30:15Z"
}
```

## Cost Estimation

Using GPT-4o-mini (as configured):
- ~$0.0001 per startup (input + output tokens)
- 1,246 startups ≈ **$0.12 - $0.15 total**
- Much cheaper than manual classification!

For comparison:
- gpt-3.5-turbo: ~$0.00005 per startup
- gpt-4o: ~$0.001 per startup

## Troubleshooting

### "OpenAI API key not found"

**Solution 1 (Recommended):** Create a `.env` file in the project root:
```bash
echo "OPENAI_API_KEY=sk-your-key-here" > .env
python classify_b2b_b2c.py
```

**Solution 2:** Export the environment variable in the same terminal session:
```bash
export OPENAI_API_KEY='your-key-here'
python classify_b2b_b2c.py
```

### Rate Limit Errors

The script includes automatic retry logic with exponential backoff. If you hit rate limits:
1. The script will automatically retry
2. If persistent, wait a few minutes and resume

### "Failed to parse JSON response"

Occasionally the AI returns malformed JSON. The script:
- Automatically retries up to 3 times
- Marks the startup as "ERROR" if all retries fail
- Continues with other startups

You can manually review ERROR classifications in the output file.

### Memory Issues

If you have a very large dataset (10,000+ startups), you might want to process in batches:

```python
# Modify classify_b2b_b2c.py to process a range
# Or create multiple smaller input files
```

## Advanced Configuration

### Change the Model

Edit `classify_b2b_b2c.py`:

```python
classifier = StartupClassifier(
    model="gpt-3.5-turbo"  # Faster and cheaper
    # or
    model="gpt-4o"  # More accurate but expensive
)
```

### Adjust Rate Limiting

```python
classifier = StartupClassifier(
    rate_limit_delay=1.0  # Increase delay between requests
)
```

### Change Save Frequency

```python
classifier.classify_all(
    save_frequency=5  # Save every 5 instead of 10
)
```

## Tips

1. **Test first**: Always run `test_classifier.py` before processing all startups
2. **Keep terminal open**: Don't close the terminal while running
3. **Monitor logs**: Check `scraper.log` for detailed information
4. **Review sample**: Manually check 10-20 classifications to verify quality
5. **Use caffeinate**: On macOS, prevent sleep with `caffeinate -diu`

## Questions?

Review the code in `classify_b2b_b2c.py` - it's well-commented and easy to modify for your specific needs!

