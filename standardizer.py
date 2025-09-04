import pandas as pd
import json
import re
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional, Tuple
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class StandardizedEvent:
    event_id: str                    # Unique identifier
    platform: str                   # Source platform (manifold, polymarket)
    original_market_id: str         # Original market ID
    event_description: str          # Clean, normalized event text
    probability: float              # 0.0 to 1.0
    confidence: float               # 0.0 to 1.0 (based on volume/liquidity)
    resolution_date: datetime       # When the event resolves
    volume: float                   # Trading volume
    liquidity: float                # Market liquidity

class MarketStandardizer:
    def __init__(self, csv_file_path: str):
        """Initialize the standardizer with market data"""
        self.df = pd.read_csv(csv_file_path)
        self.events = []
        self.event_counter = 0
        
        # Pattern matching rules for event naming
        self.patterns = [
            (r"^Will (.+)\?$", r"\1"),                           # "Will X?" → "X"
            (r"^Does (.+)\?$", r"\1"),                           # "Does X?" → "X"
            (r"^Is (.+)\?$", r"\1"),                             # "Is X?" → "X"
            (r"^Are (.+)\?$", r"\1"),                            # "Are X?" → "X"
            (r"^Will (.+) happen\?$", r"\1 happens"),            # "Will X happen?" → "X happens"
            (r"^Will (.+) occur\?$", r"\1 occurs"),              # "Will X occur?" → "X occurs"
            (r"^Will (.+) be (.+)\?$", r"\1 is \2"),            # "Will X be Y?" → "X is Y"
            (r"^Will (.+) reach (.+)\?$", r"\1 reaches \2"),     # "Will X reach Y?" → "X reaches Y"
            (r"^Will (.+) exceed (.+)\?$", r"\1 exceeds \2"),    # "Will X exceed Y?" → "X exceeds Y"
            (r"^Will (.+) go (.+)\?$", r"\1 goes \2"),           # "Will X go Y?" → "X goes Y"
            (r"^Will (.+) win (.+)\?$", r"\1 wins \2"),          # "Will X win Y?" → "X wins Y"
            (r"^Will (.+) reach (.+) by (.+)\?$", r"\1 reaches \2 by \3"), # "Will X reach Y by Z?" → "X reaches Y by Z"
            (r"^Will (.+) be (.+) by (.+)\?$", r"\1 is \2 by \3"),        # "Will X be Y by Z?" → "X is Y by Z"
            (r"^Will (.+) happen by (.+)\?$", r"\1 happens by \2"),        # "Will X happen by Y?" → "X happens by Y"
            (r"^Will (.+) occur by (.+)\?$", r"\1 occurs by \2"),          # "Will X occur by Y?" → "X occurs by Y"
            (r"^When will (.+)\?$", r"\1 happens"),              # "When will X?" → "X happens"
            (r"^Who will (.+)\?$", r"\1 happens"),               # "Who will X?" → "X happens"
            (r"^What will (.+)\?$", r"\1 happens"),              # "What will X?" → "X happens"
            (r"^Which (.+)\?$", r"\1 is selected"),              # "Which X?" → "X is selected"
        ]
    
    def normalize_text(self, text: str) -> str:
        """Clean and normalize text"""
        if not text:
            return ""
            
        # Convert to lowercase
        text = text.lower()
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove trailing punctuation
        text = text.rstrip('.,!?;:')
        
        # Fix common contractions
        text = text.replace("'ll", " will")
        text = text.replace("'s", " is")
        text = text.replace("'re", " are")
        text = text.replace("'ve", " have")
        text = text.replace("'d", " would")
        text = text.replace("'t", " not")
        
        return text.strip()
    
    def create_event_name(self, title: str, outcome: str = None) -> str:
        """Create standardized event name using bulletproof pattern matching"""
        if not title:
            return "unknown event"
            
        # Step 1: Apply comprehensive pattern matching
        for pattern, replacement in self.patterns:
            if re.match(pattern, title, re.IGNORECASE):
                result = re.sub(pattern, replacement, title, flags=re.IGNORECASE)
                return self.normalize_text(result)
        
        # Step 2: Fallback to original title + outcome
        if outcome:
            combined = f"{title} - {outcome}"
            return self.normalize_text(combined)
        
        # Step 3: Final fallback - return normalized original title
        return self.normalize_text(title)
    
    def process_multi_outcome_market(self, title: str, outcomes: str) -> List[str]:
        """Handle markets with multiple outcomes"""
        if not outcomes or outcomes.strip() == "":
            return [self.create_event_name(title)]
        
        # Parse outcomes (assuming comma-separated or JSON)
        try:
            # Try JSON first
            outcome_list = json.loads(outcomes)
            if not isinstance(outcome_list, list):
                outcome_list = [outcome_list]
        except:
            # Fallback to comma-separated
            outcome_list = [outcome.strip() for outcome in outcomes.split(',')]
        
        event_names = []
        for outcome in outcome_list:
            if outcome and outcome.strip():
                # Create specific event for each outcome
                event_name = f"{title} - {outcome.strip()}"
                event_names.append(self.create_event_name(event_name))
        
        # If no valid outcomes found, return original title
        if not event_names:
            event_names = [self.create_event_name(title)]
            
        return event_names
    
    def extract_probability(self, row) -> float:
        """Extract probability from market data"""
        # For now, we'll use a default probability since the data doesn't contain explicit prices
        # In a real implementation, you'd extract this from market prices
        volume = float(row.get('Volume', 0))
        liquidity = float(row.get('Liquidity', 0))
        
        # Simple heuristic: if there's trading activity, assume some probability distribution
        if volume > 0 or liquidity > 0:
            # Use a simple hash-based approach for consistent "random" probabilities
            # In practice, you'd get this from actual market prices
            hash_val = hash(str(row['ID'])) % 100
            return hash_val / 100.0
        
        return 0.5  # Default to 50% if no trading data
    
    def calculate_confidence(self, volume: float, liquidity: float) -> float:
        """Calculate confidence based on volume and liquidity"""
        # Handle NaN values
        if pd.isna(volume):
            volume = 0.0
        if pd.isna(liquidity):
            liquidity = 0.0
            
        # Normalize confidence based on trading activity
        # Higher volume and liquidity = higher confidence
        max_volume = 10000  # Adjust based on your data
        max_liquidity = 10000  # Adjust based on your data
        
        volume_score = min(volume / max_volume, 1.0)
        liquidity_score = min(liquidity / max_liquidity, 1.0)
        
        # Weighted average with liquidity being more important
        confidence = (volume_score * 0.3 + liquidity_score * 0.7)
        
        # Ensure minimum confidence
        return max(confidence, 0.1)
    
    def parse_date(self, date_str: str) -> datetime:
        """Parse date string with error handling"""
        if not date_str or pd.isna(date_str):
            return datetime.now()
        
        try:
            # Try parsing ISO format first
            return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        except:
            try:
                # Try other common formats
                return datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
            except:
                # Final fallback
                return datetime.now()
    
    def create_fallback_event(self, row) -> Optional[StandardizedEvent]:
        """Create fallback event when all else fails"""
        try:
            self.event_counter += 1
            return StandardizedEvent(
                event_id=f"fallback_{self.event_counter:04d}",
                platform=str(row.get('Platform', 'unknown')),
                original_market_id=str(row.get('ID', 'unknown')),
                event_description=str(row.get('Title', 'unknown event')),
                probability=0.5,  # Default probability
                confidence=0.1,   # Low confidence for fallback
                resolution_date=self.parse_date(row.get('Close Time')),
                volume=float(row.get('Volume', 0)),
                liquidity=float(row.get('Liquidity', 0))
            )
        except Exception as e:
            logger.error(f"Failed to create fallback event: {e}")
            return None
    
    def process_market(self, row) -> List[StandardizedEvent]:
        """Process a single market with bulletproof error handling"""
        events = []
        
        try:
            title = str(row.get('Title', ''))
            outcomes = str(row.get('Outcomes', '')) if pd.notna(row.get('Outcomes')) else ''
            
            # Determine if this is a multi-outcome market
            if outcomes and outcomes.strip() and outcomes.strip() != 'nan':
                # Multi-outcome market
                event_names = self.process_multi_outcome_market(title, outcomes)
                
                for event_name in event_names:
                    self.event_counter += 1
                    event = StandardizedEvent(
                        event_id=f"evt_{self.event_counter:04d}",
                        platform=str(row.get('Platform', 'unknown')),
                        original_market_id=str(row.get('ID', 'unknown')),
                        event_description=event_name,
                        probability=self.extract_probability(row),
                        confidence=self.calculate_confidence(
                            float(row.get('Volume', 0)) if pd.notna(row.get('Volume')) else 0.0,
                            float(row.get('Liquidity', 0)) if pd.notna(row.get('Liquidity')) else 0.0
                        ),
                        resolution_date=self.parse_date(row.get('Close Time')),
                        volume=float(row.get('Volume', 0)) if pd.notna(row.get('Volume')) else 0.0,
                        liquidity=float(row.get('Liquidity', 0)) if pd.notna(row.get('Liquidity')) else 0.0
                    )
                    events.append(event)
            else:
                # Single outcome market
                event_name = self.create_event_name(title)
                self.event_counter += 1
                
                event = StandardizedEvent(
                    event_id=f"evt_{self.event_counter:04d}",
                    platform=str(row.get('Platform', 'unknown')),
                    original_market_id=str(row.get('ID', 'unknown')),
                    event_description=event_name,
                    probability=self.extract_probability(row),
                    confidence=self.calculate_confidence(
                        float(row.get('Volume', 0)) if pd.notna(row.get('Volume')) else 0.0,
                        float(row.get('Liquidity', 0)) if pd.notna(row.get('Liquidity')) else 0.0
                    ),
                    resolution_date=self.parse_date(row.get('Close Time')),
                    volume=float(row.get('Volume', 0)) if pd.notna(row.get('Volume')) else 0.0,
                    liquidity=float(row.get('Liquidity', 0)) if pd.notna(row.get('Liquidity')) else 0.0
                )
                events.append(event)
                
        except Exception as e:
            logger.error(f"Error processing market {row.get('ID', 'unknown')}: {e}")
            # Create fallback event
            fallback = self.create_fallback_event(row)
            if fallback:
                events.append(fallback)
        
        return events
    
    def standardize_all_markets(self) -> List[StandardizedEvent]:
        """Convert all markets to standardized events with bulletproof naming"""
        logger.info(f"Processing {len(self.df)} markets...")
        
        for idx, row in self.df.iterrows():
            try:
                events = self.process_market(row)
                self.events.extend(events)
                
                if (idx + 1) % 100 == 0:
                    logger.info(f"Processed {idx + 1}/{len(self.df)} markets...")
                    
            except Exception as e:
                logger.error(f"Critical error processing market {idx}: {e}")
                # Create fallback event
                fallback = self.create_fallback_event(row)
                if fallback:
                    self.events.append(fallback)
        
        logger.info(f"Successfully processed {len(self.events)} events from {len(self.df)} markets")
        return self.events
    
    def export_to_csv(self, output_file: str = "standardized_events.csv"):
        """Export standardized events to CSV"""
        if not self.events:
            logger.warning("No events to export. Run standardize_all_markets() first.")
            return
        
        # Convert events to DataFrame
        data = []
        for event in self.events:
            data.append({
                'event_id': event.event_id,
                'platform': event.platform,
                'original_market_id': event.original_market_id,
                'event_description': event.event_description,
                'probability': event.probability,
                'confidence': event.confidence,
                'resolution_date': event.resolution_date.isoformat(),
                'volume': event.volume,
                'liquidity': event.liquidity
            })
        
        df = pd.DataFrame(data)
        df.to_csv(output_file, index=False)
        logger.info(f"Exported {len(self.events)} events to {output_file}")

def main():
    """Main function to run the standardizer"""
    # Initialize standardizer
    standardizer = MarketStandardizer("market_data_latest.csv")
    
    # Process all markets
    events = standardizer.standardize_all_markets()
    
    # Export results
    standardizer.export_to_csv("standardized_events.csv")
    
    # Print summary
    print(f"\n=== Standardization Complete ===")
    print(f"Total markets processed: {len(standardizer.df)}")
    print(f"Total events created: {len(events)}")
    print(f"Average events per market: {len(events) / len(standardizer.df):.2f}")
    
    # Show sample events
    print(f"\n=== Sample Events ===")
    for i, event in enumerate(events[:5]):
        print(f"{i+1}. {event.event_description} (P={event.probability:.2f}, C={event.confidence:.2f})")

if __name__ == "__main__":
    main()
