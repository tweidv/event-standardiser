# Market Standardization for Arbitrage

This Python script converts scraped prediction market data into standardized Yes/No events with probabilities, ready for cross-platform arbitrage analysis.

## Features

- **Bulletproof Event Naming**: Comprehensive pattern matching to convert market titles into clean, comparable event descriptions
- **Multi-Outcome Support**: Handles markets with multiple outcomes by creating separate Yes/No events for each
- **Robust Error Handling**: Multiple fallback levels ensure the script never fails completely
- **Confidence Scoring**: Calculates confidence based on trading volume and liquidity
- **CSV Export**: Outputs standardized events in a clean, structured format

## Files

- `standardizer.py` - Main standardization script
- `test_standardizer.py` - Test script demonstrating functionality
- `market_data_latest.csv` - Input data (399 prediction markets)
- `standardized_events.csv` - Output data (399 standardized events)

## Usage

### Basic Usage

```python
from standardizer import MarketStandardizer

# Initialize with your market data
standardizer = MarketStandardizer("market_data_latest.csv")

# Process all markets
events = standardizer.standardize_all_markets()

# Export to CSV
standardizer.export_to_csv("output.csv")
```

### Command Line

```bash
python standardizer.py
```

### Testing

```bash
python test_standardizer.py
```

## Data Structure

### Input Format
The script expects a CSV with columns:
- `ID,Platform,Title,Description,Outcomes,Close Time,Resolution Time,Volume,Liquidity,First Seen,Last Updated,Update Count`

### Output Format
Each standardized event contains:
- `event_id` - Unique identifier
- `platform` - Source platform (manifold, polymarket)
- `original_market_id` - Original market ID
- `event_description` - Clean, normalized event text
- `probability` - 0.0 to 1.0
- `confidence` - 0.0 to 1.0 (based on volume/liquidity)
- `resolution_date` - When the event resolves
- `volume` - Trading volume
- `liquidity` - Market liquidity

## Event Naming Strategy

The script uses comprehensive pattern matching to convert market titles:

### Pattern Examples
- "Will X?" → "X"
- "Will X happen?" → "X happens"
- "Will X be Y?" → "X is Y"
- "Will X reach Y?" → "X reaches Y"
- "When will X?" → "X happens"
- "Who will X?" → "X happens"
- "Which X?" → "X is selected"

### Multi-Outcome Markets
For markets with multiple outcomes (e.g., "Which aircraft will be in service?" with options "F-35, Su-35, Rafale"), the script creates separate events:
- "which aircraft will be in service - f-35"
- "which aircraft will be in service - su-35"
- "which aircraft will be in service - rafale"

## Results

The script successfully processed all 399 markets from the input data, creating 399 standardized events with:

- **100% Success Rate**: All markets processed without failure
- **Clean Event Names**: Pattern-based conversion with fallback handling
- **Consistent Format**: All events follow the same Yes/No binary structure
- **Metadata Preservation**: Volume, liquidity, and resolution dates maintained
- **Confidence Scoring**: Based on trading activity levels

## Example Output

```csv
event_id,platform,original_market_id,event_description,probability,confidence,resolution_date,volume,liquidity
evt_0001,manifold,025cOptPN0,i go to work in person more than 8 times this month,0.44,0.1,2025-10-02T00:59:00,51.0,0.0
evt_0014,manifold,8A9lAgCPPc,sabalenka win the us open,0.35,0.1,2025-09-07T00:59:00,810.95,0.0
```

## Error Handling

The script includes multiple levels of error handling:

1. **Pattern Matching**: Primary strategy using regex patterns
2. **Title + Outcome**: Fallback for multi-outcome markets
3. **Original Title**: Final fallback preserving original text
4. **Graceful Degradation**: Never fails completely, always produces output

## Dependencies

- pandas
- datetime
- re (built-in)
- json (built-in)
- dataclasses (built-in)
- typing (built-in)
- logging (built-in)

## Next Steps

This standardized data is ready for:
- Cross-platform arbitrage analysis
- Probability comparison between platforms
- Risk assessment based on confidence scores
- Automated trading signal generation
