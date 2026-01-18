# Delivery Failure Analysis System - Solution Write-up

## Problem Statement

Delivery failures and delays are one of the biggest drivers of customer dissatisfaction and revenue leakage in logistics operations. Current systems can report *how many* deliveries failed, but provide little clarity on *why* they failed. Operations managers must manually investigate across siloed systems—order logs, fleet reports, warehouse records, and customer complaints—making the process reactive, time-consuming, and error-prone.

### Key Challenges

1. **Fragmented Data**: Order & shipment data, fleet & driver logs, warehouse data, customer feedback, and contextual data (traffic, weather) exist in separate systems
2. **Unstructured Information**: Driver notes, customer complaints, and warehouse notes are unstructured and difficult to analyze systematically
3. **Lack of Correlation**: External conditions (traffic, weather) are not integrated into root cause reporting
4. **Manual Investigation**: Operations teams must manually connect dots across multiple systems to identify systemic issues

### Strategic Need

The company needs a system that can:
1. **Aggregate Multi-Domain Data** — orders, fleet logs, warehouse dispatch times, external conditions, and customer complaints
2. **Correlate Events Automatically** — e.g., link traffic spikes with late deliveries or stockouts with order cancellations
3. **Generate Human-Readable Insights** — provide narrative explanations instead of raw dashboards
4. **Surface Actionable Recommendations** — suggest operational changes (e.g., rescheduling, staffing adjustments, address verification)

---

## Approach and Methodology

### Solution Architecture

Our solution uses a **hybrid approach** combining:
- **Rule-based analysis** for structured data correlation and pattern identification
- **Machine Learning (OpenAI GPT)** for natural language understanding and insight generation
- **Data aggregation** to unify multi-domain data sources

### Key Design Principles

1. **Unified Data Model**: All data sources are aggregated into a single, order-centric dataset
2. **Natural Language Interface**: Users can ask questions in plain English, not limited to predefined queries
3. **Automated Correlation**: System automatically identifies relationships between events and outcomes
4. **Actionable Insights**: Every analysis includes specific, actionable recommendations

---

## System Architecture

### High-Level Flow

```
┌─────────────────┐
│  CSV Data Files  │
│  (8 sources)    │
└────────┬─────────┘
         │
         ▼
┌─────────────────────────┐
│  Data Aggregator        │
│  - Load CSV files       │
│  - Join on order_id     │
│  - Create unified DF    │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│  Root Cause Analyzer    │
│  - Extract failure       │
│    reasons              │
│  - Categorize causes    │
│  - Correlate events     │
│  - Identify patterns   │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│  Natural Language       │
│  Query Processor        │
│  - Intent analysis      │
│    (OpenAI)            │
│  - Entity extraction    │
│  - Data filtering      │
│  - Analysis execution   │
│  - Insight generation   │
│    (OpenAI)            │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│  Human-Readable         │
│  Insights +             │
│  Recommendations        │
└─────────────────────────┘
```

### Component Details

#### 1. Data Aggregation Layer (`src/data_loader.py`)

**Purpose**: Unify all data sources into a single, queryable dataset

**Key Functions**:
- Loads 8 CSV files: orders, warehouses, warehouse_logs, fleet_logs, drivers, clients, feedback, external_factors
- Performs left joins on `order_id` and related foreign keys
- Handles date type conversions
- Validates data integrity

**Output**: Single pandas DataFrame with 34,641 records and 69 columns

#### 2. Root Cause Analysis Engine (`src/analysis/`)

**Purpose**: Identify and categorize root causes of delivery failures

**Components**:
- **TextProcessor** (`src/utils/text_processor.py`): Extracts issues from unstructured notes using regex patterns
- **CorrelationEngine** (`src/analysis/correlation_engine.py`): Analyzes correlations between:
  - Traffic conditions and delays
  - Stockouts and cancellations
  - Weather conditions and delays
  - Warehouse issues and failures
  - Time-based patterns (day of week, hour of day)
- **RootCauseAnalyzer** (`src/analysis/root_cause_analyzer.py`): Orchestrates analysis and categorizes causes into:
  - Warehouse issues
  - Fleet issues
  - External factors
  - Customer issues
  - Unknown

#### 3. Natural Language Query Processor (`src/queries/`)

**Purpose**: Process natural language queries and generate insights

**Components**:
- **QueryIntentAnalyzer** (`src/queries/query_intent_analyzer.py`): Uses OpenAI to understand query intent (root_cause, comparison, trend, performance, prediction, general)
- **EntityExtractor** (`src/queries/entity_extractor.py`): Extracts entities (cities, warehouses, clients, drivers, dates) from queries
- **DataFilter** (`src/queries/data_filter.py`): Applies filters to aggregated data based on extracted entities
- **AnalysisExecutor** (`src/queries/analysis_executor.py`): Executes appropriate analysis based on query type
- **NaturalLanguageQueryProcessor** (`src/queries/natural_language_processor.py`): Main orchestrator that:
  1. Analyzes query intent using OpenAI
  2. Extracts entities and time periods
  3. Filters data dynamically
  4. Executes analysis
  5. Generates human-readable insights and recommendations using OpenAI

---

## How Natural Language Queries Work

### Step-by-Step Process

1. **User Query**: User asks a question in natural language
   ```
   "Why were deliveries delayed in Mumbai yesterday?"
   ```

2. **Intent Analysis** (OpenAI):
   - Determines query type: `root_cause`
   - Identifies analysis focus: "delivery delays in Mumbai yesterday"

3. **Entity Extraction**:
   - City: "Mumbai"
   - Time period: "yesterday" → converted to date range (2026-01-17 to 2026-01-17)

4. **Data Filtering**:
   - Filters aggregated data for:
     - `city == "Mumbai"`
     - `order_date` between 2026-01-17 and 2026-01-17

5. **Analysis Execution**:
   - Runs root cause analysis on filtered data
   - Identifies top failure reasons
   - Correlates with external factors (traffic, weather)
   - Calculates delay statistics

6. **Insight Generation** (OpenAI):
   - Synthesizes analysis results into human-readable narrative
   - Generates actionable recommendations
   - Formats output with specific numbers and percentages

7. **Output**:
   - Human-readable insight (2-4 paragraphs)
   - Numbered list of recommendations
   - Data summary (optional)

### Example Query Types Supported

- **Root Cause**: "Why did deliveries fail?"
- **Comparison**: "Compare performance between Mumbai and Delhi"
- **Trend**: "Show me failure trends over the last 3 months"
- **Performance**: "Show me warehouse 9 performance"
- **Prediction**: "What risks should we expect with new client onboarding?"
- **General**: Any other question about delivery data

---

## Key Features

### 1. Multi-Domain Data Aggregation

- Combines 8 data sources into unified dataset
- Handles one-to-many relationships (multiple logs per order)
- Preserves all relevant context (warehouse notes, driver notes, feedback, external factors)

### 2. Automated Event Correlation

- Links traffic spikes with delivery delays
- Correlates stockouts with order cancellations
- Identifies weather impact on delivery performance
- Analyzes time-based patterns (day of week, hour of day)

### 3. Unstructured Text Processing

- Extracts issues from warehouse notes (stock delays, slow packing, system issues)
- Processes driver notes (breakdowns, address issues, congestion)
- Analyzes customer feedback sentiment

### 4. Natural Language Interface

- No predefined queries required
- Users can ask any question about delivery data
- System understands context and intent automatically

### 5. Actionable Recommendations

- Every insight includes specific, actionable recommendations
- Recommendations are tailored to the query context
- Includes operational changes (staffing, scheduling, verification)

---

## Technical Implementation

### Technology Stack

- **Python 3.8+**: Core language
- **pandas**: Data manipulation and aggregation
- **OpenAI API**: Natural language understanding and generation
- **Standard Library**: Logging, path handling, JSON processing

### Data Flow

1. **Input**: 8 CSV files in `data/` directory
2. **Processing**: 
   - Data aggregation (Task 001)
   - Root cause analysis (Task 002)
   - Natural language processing (Task 003)
3. **Output**: 
   - JSON files with query results
   - Human-readable text files
   - Console output with insights and recommendations

### Production Standards

- **Logging**: Comprehensive logging at INFO level
- **Error Handling**: Try-except blocks with graceful fallbacks
- **Type Hints**: All functions have type annotations
- **Docstrings**: All classes and methods documented
- **Modular Design**: Separate modules for each component
- **Test Suite**: Unit tests for all major components
- **Validation**: Data validation at aggregation stage

---

## Use Cases

The system successfully handles all 6 example use cases:

1. ✅ **City-specific delay analysis**: "Why were deliveries delayed in Mumbai yesterday?"
2. ✅ **Client-specific failure analysis**: "Why did client 337 orders fail in the past week?"
3. ✅ **Warehouse-specific analysis**: "Explain the top reasons for delivery failures linked to Warehouse 9 in August?"
4. ✅ **City comparison**: "Compare delivery failure causes between Mumbai and Delhi last month?"
5. ✅ **Festival period analysis**: "What are the likely causes of delivery failures during the festival period, and how should we prepare?"
6. ✅ **New client onboarding**: "If we onboard Client Y with ~20,000 extra monthly orders, what new failure risks should we expect and how do we mitigate them?"

And many more—the system is not limited to these examples.

---

## Benefits

1. **Time Savings**: Reduces manual investigation time from hours to seconds
2. **Proactive Operations**: Identifies systemic issues before they become critical
3. **Data-Driven Decisions**: Provides quantitative insights with specific recommendations
4. **Accessibility**: Natural language interface makes insights accessible to non-technical users
5. **Scalability**: Can handle any query about delivery data, not just predefined use cases

---

## Future Enhancements

1. **Machine Learning Models**: Train custom models for failure prediction
2. **Real-time Processing**: Stream processing for live data updates
3. **Dashboard Integration**: Visual dashboards with interactive charts
4. **Alert System**: Automated alerts for critical issues
5. **Historical Trend Analysis**: Long-term trend analysis and forecasting

---

## Conclusion

This solution successfully addresses the core problem of fragmented delivery failure data by:
- Aggregating multi-domain data into a unified model
- Automatically correlating events and identifying root causes
- Providing natural language query capabilities
- Generating actionable insights and recommendations

The system is production-ready, well-tested, and extensible for future enhancements.
