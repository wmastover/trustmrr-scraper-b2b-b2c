"""B2B/B2C Startup Classification Script

Uses OpenAI API to classify startups as B2B, B2C, or B2B/B2C based on their
description, category, and website information.
"""

import os
import json
import time
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List

from dotenv import load_dotenv
from openai import OpenAI
from tqdm import tqdm

from scraper.utils import load_json, save_json, logger

# Load environment variables from .env file
load_dotenv()

# Configure logging
logger = logging.getLogger(__name__)


class StartupClassifier:
    """Classifies startups as B2B or B2C using OpenAI API"""
    
    def __init__(
        self, 
        api_key: Optional[str] = None,
        model: str = "gpt-4o-mini",
        input_file: str = "data/startups_detailed.json",
        output_file: str = "data/startups_detailed_classified.json",
        max_retries: int = 3,
        rate_limit_delay: float = 0.5
    ):
        """
        Initialize the classifier
        
        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
            model: OpenAI model to use
            input_file: Path to input JSON file with startup data
            output_file: Path to output JSON file
            max_retries: Maximum number of retries for failed API calls
            rate_limit_delay: Delay between API calls in seconds
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key not found. Set OPENAI_API_KEY environment variable.")
        
        self.client = OpenAI(api_key=self.api_key)
        self.model = model
        self.input_file = input_file
        self.output_file = output_file
        self.max_retries = max_retries
        self.rate_limit_delay = rate_limit_delay
        
        logger.info(f"Initialized StartupClassifier with model: {model}")
    
    def load_data(self) -> List[Dict[str, Any]]:
        """Load startup data from input file"""
        logger.info(f"Loading data from {self.input_file}")
        data = load_json(self.input_file)
        
        if not data:
            raise FileNotFoundError(f"Could not load data from {self.input_file}")
        
        logger.info(f"Loaded {len(data)} startups")
        return data
    
    def load_existing_results(self) -> List[Dict[str, Any]]:
        """Load existing classification results if available"""
        if Path(self.output_file).exists():
            logger.info(f"Found existing results at {self.output_file}")
            data = load_json(self.output_file)
            if data:
                already_classified = sum(1 for s in data if s.get('business_type'))
                logger.info(f"Already classified: {already_classified}/{len(data)} startups")
                return data
        return []
    
    def create_classification_prompt(self, startup: Dict[str, Any]) -> str:
        """Create a prompt for the OpenAI API to classify the startup"""
        name = startup.get('name', 'Unknown')
        description = startup.get('description', 'No description available')
        category = startup.get('category', 'Unknown')
        website = startup.get('website', 'No website')
        
        prompt = f"""Classify this startup as B2B (Business-to-Business), B2C (Business-to-Consumer), or B2B/B2C (serves both markets).

Startup Information:
- Name: {name}
- Description: {description}
- Category: {category}
- Website: {website}

Respond ONLY with a JSON object in this exact format:
{{
  "business_type": "B2B" or "B2C" or "B2B/B2C",
  "reasoning": "Brief explanation (1-2 sentences)"
}}

Guidelines:
- B2B: Sells products/services to other businesses (e.g., SaaS for companies, business tools)
- B2C: Sells directly to individual consumers (e.g., e-commerce, consumer apps)
- B2B/B2C: Serves both markets (e.g., payment platforms, marketplace platforms)
- Consider the description and category carefully
- If unclear, make your best judgment based on available information"""

        return prompt
    
    def classify_startup(self, startup: Dict[str, Any]) -> Dict[str, Any]:
        """
        Classify a single startup using OpenAI API
        
        Returns:
            Dict with 'business_type' and 'reasoning' keys
        """
        for attempt in range(self.max_retries):
            try:
                prompt = self.create_classification_prompt(startup)
                
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": "system", 
                            "content": "You are a business analyst expert at classifying companies as B2B or B2C. Always respond with valid JSON only."
                        },
                        {
                            "role": "user", 
                            "content": prompt
                        }
                    ],
                    temperature=0.3,
                    max_tokens=150
                )
                
                # Parse the response
                result_text = response.choices[0].message.content.strip()
                
                # Try to extract JSON from the response
                # Sometimes the model wraps it in markdown code blocks
                if "```json" in result_text:
                    result_text = result_text.split("```json")[1].split("```")[0].strip()
                elif "```" in result_text:
                    result_text = result_text.split("```")[1].split("```")[0].strip()
                
                result = json.loads(result_text)
                
                # Validate the result
                business_type = result.get('business_type', '').upper()
                if business_type not in ['B2B', 'B2C', 'B2B/B2C']:
                    raise ValueError(f"Invalid business_type: {business_type}")
                
                result['business_type'] = business_type
                
                # Add rate limiting delay
                time.sleep(self.rate_limit_delay)
                
                return result
            
            except json.JSONDecodeError as e:
                logger.warning(f"Failed to parse JSON response for {startup.get('name')}: {e}")
                logger.debug(f"Response was: {result_text}")
                if attempt < self.max_retries - 1:
                    wait_time = (2 ** attempt) * self.rate_limit_delay
                    logger.info(f"Retrying in {wait_time}s...")
                    time.sleep(wait_time)
            
            except Exception as e:
                logger.warning(f"API call failed for {startup.get('name')}: {e}")
                if attempt < self.max_retries - 1:
                    wait_time = (2 ** attempt) * self.rate_limit_delay
                    logger.info(f"Retrying in {wait_time}s...")
                    time.sleep(wait_time)
        
        # If all retries failed, return error
        return {
            'business_type': 'ERROR',
            'reasoning': f'Failed to classify after {self.max_retries} attempts'
        }
    
    def classify_all(self, save_frequency: int = 10) -> List[Dict[str, Any]]:
        """
        Classify all startups in the input file
        
        Args:
            save_frequency: Save results every N classifications
            
        Returns:
            List of startups with classification data added
        """
        # Load data
        startups = self.load_data()
        
        # Check for existing results
        existing_results = self.load_existing_results()
        if existing_results and len(existing_results) == len(startups):
            # Merge existing results
            startups = existing_results
        
        # Count how many need classification
        to_classify = [s for s in startups if not s.get('business_type')]
        already_classified = len(startups) - len(to_classify)
        
        logger.info(f"Startups to classify: {len(to_classify)}/{len(startups)}")
        
        if not to_classify:
            logger.info("All startups are already classified!")
            return startups
        
        # Classify startups with progress bar
        logger.info("Starting classification...")
        
        classified_count = 0
        with tqdm(total=len(to_classify), desc="Classifying startups", unit="startup") as pbar:
            for startup in startups:
                # Skip if already classified
                if startup.get('business_type'):
                    continue
                
                # Classify the startup
                classification = self.classify_startup(startup)
                
                # Add classification fields to startup
                startup['business_type'] = classification['business_type']
                startup['classification_reasoning'] = classification.get('reasoning', '')
                startup['classified_at'] = datetime.utcnow().isoformat() + 'Z'
                
                classified_count += 1
                pbar.update(1)
                
                # Save periodically
                if classified_count % save_frequency == 0:
                    self.save_results(startups)
                    logger.info(f"Progress saved: {already_classified + classified_count}/{len(startups)} classified")
        
        # Final save
        self.save_results(startups)
        
        logger.info("Classification complete!")
        self.print_summary(startups)
        
        return startups
    
    def save_results(self, startups: List[Dict[str, Any]]) -> None:
        """Save classification results to output file"""
        save_json(startups, self.output_file)
    
    def print_summary(self, startups: List[Dict[str, Any]]) -> None:
        """Print classification summary"""
        b2b_count = sum(1 for s in startups if s.get('business_type') == 'B2B')
        b2c_count = sum(1 for s in startups if s.get('business_type') == 'B2C')
        both_count = sum(1 for s in startups if s.get('business_type') == 'B2B/B2C')
        error_count = sum(1 for s in startups if s.get('business_type') == 'ERROR')
        
        print("\n" + "="*60)
        print("CLASSIFICATION SUMMARY")
        print("="*60)
        print(f"Total Startups: {len(startups)}")
        print(f"B2B: {b2b_count} ({b2b_count/len(startups)*100:.1f}%)")
        print(f"B2C: {b2c_count} ({b2c_count/len(startups)*100:.1f}%)")
        print(f"B2B/B2C: {both_count} ({both_count/len(startups)*100:.1f}%)")
        if error_count:
            print(f"Errors: {error_count}")
        print(f"\nResults saved to: {self.output_file}")
        print("="*60 + "\n")


def main():
    """Main entry point"""
    try:
        classifier = StartupClassifier()
        classifier.classify_all()
    
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        print(f"\nError: {e}")
        print("\nUsage:")
        print("  export OPENAI_API_KEY='your-api-key-here'")
        print("  python classify_b2b_b2c.py")
        return 1
    
    except KeyboardInterrupt:
        logger.info("Classification interrupted by user")
        print("\n\nClassification interrupted. Progress has been saved.")
        print("Run the script again to continue from where you left off.")
        return 1
    
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        print(f"\nUnexpected error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())

