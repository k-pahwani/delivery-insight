# Talking Points for Video Demo

## Introduction (30 seconds)

**What to say:**
- "Today I'll demonstrate the Delivery Failure Analysis System, a natural language query system that helps identify root causes of delivery failures and generates actionable insights."
- "This system addresses a common problem in logistics: we know how many deliveries failed, but we don't always know why."
- "The system aggregates data from multiple sources, correlates events automatically, and provides human-readable insights with recommendations."

**What to show:**
- Project structure (brief overview)
- README file (setup instructions)

---

## System Overview (1 minute)

**What to say:**
- "The system has three main components:"
  1. "Data Aggregation: Combines 8 CSV files into a unified dataset"
  2. "Root Cause Analysis: Identifies and categorizes failure causes"
  3. "Natural Language Processor: Uses OpenAI to understand queries and generate insights"

**What to show:**
- Architecture diagram from `docs/architecture_diagram.md`
- Data flow diagram

---

## Demo Setup (30 seconds)

**What to say:**
- "Let me show you how to set up and run the system."
- "First, we activate the virtual environment..."
- "Then we run the main script with a natural language query."

**What to show:**
```bash
source venv/bin/activate
python main.py "What are the main causes of delivery failures?"
```

**Key points:**
- Virtual environment ensures dependencies are isolated
- Simple command-line interface
- Natural language queries (no SQL or complex syntax)

---

## Use Case 1: City-Specific Delay Analysis (1 minute)

**Query:** "Why were deliveries delayed in Mumbai yesterday?"

**What to say:**
- "Let's start with a city-specific query about yesterday's delays."
- "The system extracts the city (Mumbai) and time period (yesterday) from the query."
- "It filters the data and performs root cause analysis."
- "Notice how the insight is written in plain English, not raw statistics."

**What to show:**
- Console output showing the query
- Insight section (narrative explanation)
- Recommendations section (numbered list)

**Key points:**
- Natural language understanding
- Automatic entity extraction
- Human-readable insights

---

## Use Case 2: Client-Specific Failure Analysis (1 minute)

**Query:** "Why did client 337 orders fail in the past week?"

**What to say:**
- "Here's a client-specific query."
- "The system identifies the client ID and time period."
- "It analyzes failures specific to this client and provides recommendations."

**What to show:**
- Query execution
- Client-specific insights
- Actionable recommendations

**Key points:**
- Flexible entity extraction (client IDs, cities, warehouses, dates)
- Time period parsing (natural language dates)

---

## Use Case 3: Warehouse-Specific Analysis (1 minute)

**Query:** "Explain the top reasons for delivery failures linked to Warehouse 9 in August?"

**What to say:**
- "This query focuses on a specific warehouse and time period."
- "The system correlates warehouse issues with delivery failures."
- "It identifies patterns like stockouts, slow packing, and system issues."

**What to show:**
- Warehouse-specific analysis
- Root cause categorization
- Pattern identification

**Key points:**
- Multi-faceted analysis (warehouse + time)
- Pattern recognition

---

## Use Case 4: City Comparison (1 minute)

**Query:** "Compare delivery failure causes between Mumbai and Delhi last month?"

**What to say:**
- "This is a comparison query between two cities."
- "The system recognizes the comparison intent and performs side-by-side analysis."
- "It highlights differences in failure causes between cities."

**What to show:**
- Comparison analysis output
- Side-by-side metrics
- Comparative insights

**Key points:**
- Query type recognition (comparison vs root cause)
- Multi-entity analysis

---

## Use Case 5: Festival Period Analysis (1 minute)

**Query:** "What are the likely causes of delivery failures during the festival period, and how should we prepare?"

**What to say:**
- "This query combines risk analysis with preparation recommendations."
- "The system analyzes historical patterns and provides proactive recommendations."
- "It identifies likely failure causes and suggests mitigation strategies."

**What to show:**
- Risk analysis output
- Preparation recommendations
- Predictive insights

**Key points:**
- Predictive analysis capabilities
- Proactive recommendations

---

## Use Case 6: New Client Onboarding (1 minute)

**Query:** "If we onboard Client Y with ~20,000 extra monthly orders, what new failure risks should we expect and how do we mitigate them?"

**What to say:**
- "This query demonstrates predictive risk assessment."
- "The system analyzes current capacity and identifies potential risks."
- "It provides specific mitigation strategies for the new scenario."

**What to show:**
- Risk assessment output
- Mitigation strategies
- Capacity planning insights

**Key points:**
- Predictive capabilities
- Actionable mitigation strategies

---

## System Capabilities (1 minute)

**What to say:**
- "The system can handle any natural language query, not just these 6 examples."
- "It automatically understands query intent: root cause, comparison, trend, performance, prediction."
- "It extracts entities dynamically: cities, warehouses, clients, drivers, dates."
- "It generates insights using OpenAI, making them human-readable and actionable."

**What to show:**
- `examples/example_queries.md` (various query types)
- System flexibility demonstration

**Key points:**
- Not limited to predefined queries
- Flexible and extensible
- Human-readable output

---

## Technical Highlights (1 minute)

**What to say:**
- "The system is built with production standards:"
  - "Comprehensive logging for debugging"
  - "Error handling with graceful fallbacks"
  - "Modular design for maintainability"
  - "Type hints and docstrings for code clarity"
  - "Unit tests for validation"

**What to show:**
- Code structure (`src/` directory)
- Test suite (`tests/` directory)
- Documentation (`docs/` directory)

**Key points:**
- Production-ready code
- Well-documented
- Tested and validated

---

## Output and Results (30 seconds)

**What to say:**
- "All query results are saved automatically."
- "JSON files contain structured data for programmatic access."
- "Text files provide human-readable output for sharing."

**What to show:**
- `outputs/` directory structure
- Sample output files (JSON and TXT)

**Key points:**
- Automatic result saving
- Multiple output formats

---

## Conclusion (30 seconds)

**What to say:**
- "This system transforms fragmented delivery data into actionable insights."
- "It saves time by automating root cause analysis."
- "It makes insights accessible through natural language queries."
- "The system is production-ready and can be extended for future needs."

**What to show:**
- Summary of capabilities
- Benefits overview
- Next steps (if applicable)

**Key points:**
- Problem solved: automated root cause analysis
- Benefits: time savings, data-driven decisions
- Future-ready: extensible architecture

---

## Tips for Recording

1. **Pacing:**
   - Pause after each query to let output display
   - Allow time to read insights and recommendations
   - Don't rush through explanations

2. **Screen Recording:**
   - Use clear, readable fonts
   - Zoom in on important output sections
   - Highlight key points with cursor or annotations

3. **Voice:**
   - Speak clearly and at moderate pace
   - Emphasize key concepts (natural language, automated, actionable)
   - Pause between sections

4. **Demonstration:**
   - Run queries sequentially
   - Show both console output and saved files
   - Highlight different query types

5. **Error Handling:**
   - If a query fails, explain the error handling
   - Show how the system gracefully handles edge cases
   - Mention fallback mechanisms

6. **Total Time:**
   - Target: 10-12 minutes for full demo
   - Can be split into shorter segments if needed
   - Each use case: 1-1.5 minutes

---

## Quick Reference

**Setup Commands:**
```bash
cd delivery-insight
source venv/bin/activate
python main.py "your query here"
```

**Demo Script:**
```bash
python demo/demo_script.py
```

**Output Locations:**
- Query results: `outputs/query_result_*.json`
- Use case outputs: `outputs/use_case_results/`
- Demo results: `outputs/demo_results/`
