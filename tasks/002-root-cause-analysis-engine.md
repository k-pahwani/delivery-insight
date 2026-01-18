# Task 002: Root Cause Analysis Engine

## Objective
Develop a root cause analysis module that automatically identifies and correlates delivery failures with underlying causes.

## Responsibilities
- Extract failure reasons from multiple sources:
  - Order status (Failed/Returned) + failure_reason field
  - Warehouse log notes (Stock delay, Slow packing, System issue)
  - Fleet log notes (Address not found, Breakdown, Heavy congestion)
  - External factors (Traffic, Weather, Events)
- Correlate failures with patterns:
  - Warehouse-specific issues
  - Driver/route performance
  - Time-based patterns
  - External factor impact
- Categorize root causes (Warehouse, Fleet, External, Customer-related)
- Generate structured analysis results

## Validation Against Requirements
✅ **Correlate Events Automatically** - Links traffic spikes with delays, stockouts with cancellations
✅ **Identifies Systemic Issues** - Finds recurring bottlenecks at warehouses, delays by delivery windows
✅ **Structured Analysis** - Provides categorized root causes for NLP processor

## Output
- Structured root cause analysis results
- Correlation patterns between events and failures
- Categorized failure reasons

## Files to Create
- `src/analysis/root_cause_analyzer.py`
- `src/analysis/correlation_engine.py`
- `src/utils/text_processor.py`

## Estimated Time
3-4 hours

## Dependencies
- pandas
- Regular expressions
- Optional: simple NLP for text analysis
