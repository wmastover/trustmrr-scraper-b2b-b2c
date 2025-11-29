"""Test script for B2B/B2C classifier - uses a small sample"""

import json
from dotenv import load_dotenv
from classify_b2b_b2c import StartupClassifier

# Load environment variables from .env file
load_dotenv()

def create_test_sample():
    """Create a small test sample from the full dataset"""
    # Load full data
    with open('data/startups_detailed.json', 'r', encoding='utf-8') as f:
        all_startups = json.load(f)
    
    # Take first 5 startups for testing
    test_sample = all_startups[:5]
    
    # Save test sample
    with open('data/test_sample.json', 'w', encoding='utf-8') as f:
        json.dump(test_sample, f, indent=2, ensure_ascii=False)
    
    print(f"Created test sample with {len(test_sample)} startups")
    for startup in test_sample:
        print(f"  - {startup.get('name')} ({startup.get('category')})")
    
    return test_sample

def run_test():
    """Run classifier on test sample"""
    print("\n" + "="*60)
    print("TESTING B2B/B2C CLASSIFIER")
    print("="*60 + "\n")
    
    # Create test sample
    test_sample = create_test_sample()
    
    # Initialize classifier with test files
    classifier = StartupClassifier(
        input_file='data/test_sample.json',
        output_file='data/test_sample_classified.json',
        rate_limit_delay=1.0  # Slower for testing
    )
    
    # Run classification
    print("\nStarting classification...\n")
    results = classifier.classify_all(save_frequency=2)
    
    # Print detailed results
    print("\n" + "="*60)
    print("DETAILED RESULTS")
    print("="*60)
    for startup in results:
        print(f"\nStartup: {startup.get('name')}")
        print(f"  Category: {startup.get('category')}")
        print(f"  Description: {startup.get('description', 'N/A')[:80]}...")
        print(f"  Classification: {startup.get('business_type')}")
        print(f"  Reasoning: {startup.get('classification_reasoning')}")
    
    print("\n" + "="*60)
    print("TEST COMPLETE")
    print("="*60)
    print("\nTest files created:")
    print("  - data/test_sample.json")
    print("  - data/test_sample_classified.json")

if __name__ == "__main__":
    run_test()

