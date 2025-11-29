"""Export classified startups to CSV"""

import json
import pandas as pd
from pathlib import Path

def export_classified_to_csv():
    """Convert startups_detailed_classified.json to CSV"""
    
    # Load the classified data
    print("Loading classified data...")
    with open('data/startups_detailed_classified.json', 'r', encoding='utf-8') as f:
        startups = json.load(f)
    
    print(f"Loaded {len(startups)} startups")
    
    # Prepare data for CSV
    csv_data = []
    
    for startup in startups:
        csv_data.append({
            'name': startup.get('name', ''),
            'slug': startup.get('slug', ''),
            'business_type': startup.get('business_type', ''),
            'classification_reasoning': startup.get('classification_reasoning', ''),
            'category': startup.get('category', ''),
            'description': startup.get('description', ''),
            'website': startup.get('website', ''),
            'country_name': startup.get('country_name', ''),
            'country_code': startup.get('country_code', ''),
            'founder': startup.get('founder', ''),
            'total_revenue': startup.get('total_revenue', 0),
            'total_revenue_formatted': startup.get('total_revenue_formatted', ''),
            'mrr': startup.get('mrr', 0),
            'mrr_formatted': startup.get('mrr_formatted', ''),
            'revenue_period': startup.get('revenue_period', ''),
            'classified_at': startup.get('classified_at', ''),
            'url': startup.get('url', '')
        })
    
    # Create DataFrame
    df = pd.DataFrame(csv_data)
    
    # Sort by total revenue (descending)
    df = df.sort_values('total_revenue', ascending=False)
    
    # Save to CSV
    output_path = 'output/startups_classified.csv'
    Path('output').mkdir(exist_ok=True)
    df.to_csv(output_path, index=False, encoding='utf-8')
    
    print(f"\n✅ Exported to: {output_path}")
    
    # Print summary
    print(f"\nClassification Summary:")
    print(f"  Total startups: {len(df)}")
    print(f"  B2B: {len(df[df['business_type'] == 'B2B'])} ({len(df[df['business_type'] == 'B2B'])/len(df)*100:.1f}%)")
    print(f"  B2C: {len(df[df['business_type'] == 'B2C'])} ({len(df[df['business_type'] == 'B2C'])/len(df)*100:.1f}%)")
    print(f"  B2B/B2C: {len(df[df['business_type'] == 'B2B/B2C'])} ({len(df[df['business_type'] == 'B2B/B2C'])/len(df)*100:.1f}%)")
    
    errors = len(df[df['business_type'] == 'ERROR'])
    if errors > 0:
        print(f"  Errors: {errors}")
    
    print(f"\nTop 10 B2B Startups by Revenue:")
    b2b_df = df[df['business_type'] == 'B2B'].head(10)
    for i, row in b2b_df.iterrows():
        print(f"  {row['name']} - {row['total_revenue_formatted']}")
    
    print(f"\nTop 10 B2C Startups by Revenue:")
    b2c_df = df[df['business_type'] == 'B2C'].head(10)
    for i, row in b2c_df.iterrows():
        print(f"  {row['name']} - {row['total_revenue_formatted']}")
    
    print(f"\n✨ Done! CSV saved to {output_path}")

if __name__ == "__main__":
    export_classified_to_csv()

