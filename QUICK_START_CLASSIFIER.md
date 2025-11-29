# Quick Start: B2B/B2C Classifier

## 3-Step Quick Start

### 1. Install dependencies
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Add API Key to .env file
Create a `.env` file in the project root (already done ✅):
```bash
OPENAI_API_KEY=sk-your-api-key-here
```

### 3. Run Test
```bash
# Test on 5 startups first
python test_classifier.py

# If test looks good, run on all startups
python classify_b2b_b2c.py
```

## That's it! 

Results will be in: `data/startups_detailed_classified.json`

See [CLASSIFIER_GUIDE.md](CLASSIFIER_GUIDE.md) for detailed documentation.

---

## Quick Commands

```bash
# Test (5 startups)
python test_classifier.py

# Full run (all startups)
python classify_b2b_b2c.py

# Resume after interruption (just run again)
python classify_b2b_b2c.py
```

## Expected Time & Cost

- **Test**: ~15 seconds, ~$0.0005
- **Full run (1,246 startups)**: ~40 minutes, ~$0.12-0.15

## Output Fields Added

Each startup will get:
- `business_type`: "B2B", "B2C", or "B2B/B2C"
- `classification_reasoning`: Brief explanation
- `classified_at`: Timestamp

