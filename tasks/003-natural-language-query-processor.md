# Task 003: Natural Language Query Processor

## Objective
Build a flexible natural language query processor using OpenAI that understands and answers any user query about delivery failures and logistics.

## Responsibilities
- Use OpenAI to understand query intent and extract:
  - Entities (cities, warehouses, drivers, clients, dates)
  - Metrics (failure rates, delays, counts, trends)
  - Time periods (absolute and relative dates)
  - Comparison requests
  - Root cause analysis requests
- Dynamically filter aggregated data based on query
- Execute analysis using root cause analyzer
- Use OpenAI to generate human-readable insights with:
  - Direct answers to questions
  - Statistics and numbers
  - Key patterns identified
  - Actionable recommendations
- Handle errors gracefully with fallbacks

## Validation Against Requirements
✅ **Generate Human-Readable Insights** - OpenAI creates narrative explanations instead of raw dashboards
✅ **Surface Actionable Recommendations** - Suggests operational changes (rescheduling, staffing, address verification)
✅ **Answer Any Query** - Not limited to specific use cases, handles general questions
✅ **Test with 6 Examples** - Can answer all 6 sample use cases

## Output
- Natural language insights answering user queries
- Structured data summaries
- Actionable recommendations

## Files to Create
- `src/queries/natural_language_processor.py`
- `src/queries/query_intent_analyzer.py`
- `src/queries/entity_extractor.py`
- `src/queries/data_filter.py`
- `src/queries/analysis_executor.py`
- `main.py`

## Estimated Time
4-5 hours

## Dependencies
- openai library
- pandas
- All previous modules (data aggregation, root cause analysis)
