#!/usr/bin/env python3
"""
Test script to demonstrate the MarketStandardizer functionality
"""

from standardizer import MarketStandardizer
import pandas as pd

def test_standardizer():
    """Test the standardizer with sample data"""
    print("=== Testing Market Standardizer ===\n")
    
    # Initialize standardizer
    standardizer = MarketStandardizer("market_data_latest.csv")
    
    # Test individual functions
    print("1. Testing text normalization:")
    test_titles = [
        "Will Sabalenka win the US Open?",
        "Does the US population exceed 350 million by 2030?",
        "Will the stock market reach new highs?",
        "Which aircraft will be in service with the Indonesian Air Force in 2035?"
    ]
    
    for title in test_titles:
        normalized = standardizer.create_event_name(title)
        print(f"   '{title}' → '{normalized}'")
    
    print("\n2. Testing pattern matching:")
    patterns_to_test = [
        ("Will X happen?", "X happens"),
        ("Will X be Y?", "X is Y"),
        ("Will X reach Y?", "X reaches Y"),
        ("When will X?", "X happens"),
        ("Who will X?", "X happens"),
        ("Which X?", "X is selected")
    ]
    
    for pattern, expected in patterns_to_test:
        result = standardizer.create_event_name(pattern)
        print(f"   '{pattern}' → '{result}'")
    
    print("\n3. Testing multi-outcome processing:")
    test_outcomes = [
        "F-35, Su-35, Rafale",
        '["Option A", "Option B", "Option C"]',
        ""
    ]
    
    for outcomes in test_outcomes:
        events = standardizer.process_multi_outcome_market("Which option will win?", outcomes)
        print(f"   Outcomes: '{outcomes}' → {len(events)} events")
        for event in events:
            print(f"     - {event}")
    
    print("\n4. Testing confidence calculation:")
    test_cases = [
        (1000, 500, "High volume, medium liquidity"),
        (100, 2000, "Low volume, high liquidity"),
        (0, 0, "No trading activity"),
        (5000, 8000, "Very high activity")
    ]
    
    for volume, liquidity, description in test_cases:
        confidence = standardizer.calculate_confidence(volume, liquidity)
        print(f"   {description}: Volume={volume}, Liquidity={liquidity} → Confidence={confidence:.3f}")
    
    print("\n5. Processing sample markets:")
    # Process first 5 markets as examples
    sample_events = []
    for idx, row in standardizer.df.head(5).iterrows():
        events = standardizer.process_market(row)
        sample_events.extend(events)
        print(f"   Market {idx+1}: '{row['Title']}' → {len(events)} event(s)")
        for event in events:
            print(f"     - {event.event_description} (P={event.probability:.2f}, C={event.confidence:.2f})")
    
    print(f"\n=== Test Complete ===")
    print(f"Processed {len(sample_events)} sample events successfully!")

if __name__ == "__main__":
    test_standardizer()
