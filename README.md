# Delivery Failure Analysis System

A natural language query system for analyzing delivery failures and logistics performance using OpenAI and data analytics.

## Overview

This system aggregates multi-domain logistics data and provides natural language query capabilities to understand delivery failures, delays, and performance issues. It automatically correlates events, identifies root causes, and generates actionable insights.

## Features

- **Multi-Domain Data Aggregation**: Combines orders, warehouse logs, fleet logs, feedback, and external factors
- **Root Cause Analysis**: Automatically identifies and categorizes failure causes
- **Natural Language Queries**: Ask questions in plain English using OpenAI
- **Event Correlation**: Links traffic spikes with delays, stockouts with cancellations
- **Human-Readable Insights**: Generates narrative explanations with actionable recommendations
- **Flexible Querying**: Supports any question, not limited to predefined use cases

## Project Structure

```
delivery-insight/
├── data/                          # Input CSV files
│   ├── warehouses.csv
│   ├── orders.csv
│   ├── warehouse_logs.csv
│   ├── fleet_logs.csv
│   ├── drivers.csv
│   ├── clients.csv
│   ├── feedback.csv
│   └── external_factors.csv
├── src/                           # Source code
│   ├── data_loader.py            # Data aggregation
│   ├── analysis/                  # Root cause analysis
│   │   ├── root_cause_analyzer.py
│   │   └── correlation_engine.py
│   ├── queries/                   # Natural language processing
│   │   ├── natural_language_processor.py
│   │   ├── query_intent_analyzer.py
│   │   ├── entity_extractor.py
│   │   ├── data_filter.py
│   │   └── analysis_executor.py
│   └── utils/                      # Utilities
│       └── text_processor.py
├── config/                         # Configuration
│   └── data_paths.py
├── outputs/                        # Generated outputs
├── tests/                          # Test suites
├── tasks/                          # Task definitions
├── main.py                         # Entry point
└── requirements.txt                # Dependencies
```

## Installation

1. **Clone the repository**
   ```bash
   cd delivery-insight
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv venv
   ```

3. **Activate virtual environment**
   ```bash
   # On macOS/Linux
   source venv/bin/activate
   
   # On Windows
   venv\Scripts\activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Set up OpenAI API Key**
   ```bash
   export OPENAI_API_KEY="your-api-key-here"
   ```
   Or modify `main.py` to include your API key directly.

## Usage

**Important**: Always activate your virtual environment before running queries.

```bash
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate      # On Windows
```

After activation, you should see `(venv)` in your terminal prompt.

### Basic Query

```bash
python main.py "What are the main causes of delivery failures?"
```

**Note**: If you get `ModuleNotFoundError`, ensure:
1. Virtual environment is activated (check for `(venv)` in prompt)
2. Use `python3` instead of `python` if `python` is aliased to a different interpreter
3. Or use the venv Python directly: `venv/bin/python3 main.py "your query"`

### Example Queries

```bash
# Root cause analysis
python main.py "Why were deliveries delayed in Mumbai yesterday?"
python main.py "What are the top reasons for delivery failures?"

# Performance queries
python main.py "Show me warehouse 9 performance in August"
python main.py "Compare delivery performance between Mumbai and Delhi"

# Client-specific
python main.py "Why did client 337 orders fail in the past week?"

# Trend analysis
python main.py "Show me delivery failure trends over the last 3 months"

# General insights
python main.py "Which drivers have the highest failure rates?"
python main.py "What external factors cause the most delays?"
```

### Output

The system will:
1. Process your query
2. Display a human-readable insight
3. Provide actionable recommendations
4. Show data summary
5. Save results to `outputs/query_result_*.json`

## System Architecture

1. **Data Aggregation** (Task 001)
   - Loads and joins all CSV files
   - Creates unified dataset with order-level granularity

2. **Root Cause Analysis** (Task 002)
   - Extracts failure reasons from multiple sources
   - Correlates events (traffic, weather, warehouse issues)
   - Identifies patterns and systemic issues

3. **Natural Language Processing** (Task 003)
   - Uses OpenAI to understand query intent
   - Extracts entities and filters data dynamically
   - Generates human-readable insights with recommendations

## Requirements

- Python 3.8+
- pandas >= 1.5.0
- openai >= 1.0.0

## Testing

Run test suites:

```bash
# Test data loader
python tests/test_data_loader.py

# Test root cause analyzer
python tests/test_root_cause_analyzer.py

# Test natural language processor
python tests/test_natural_language_processor.py
```

## Data Files

The system expects the following CSV files in the `data/` directory:

- `warehouses.csv` - Warehouse master data
- `orders.csv` - Order transactions
- `warehouse_logs.csv` - Warehouse processing logs
- `fleet_logs.csv` - Delivery/transit tracking
- `drivers.csv` - Driver master data
- `clients.csv` - Client/business accounts
- `feedback.csv` - Customer feedback
- `external_factors.csv` - Traffic, weather, events

## Configuration

Data file paths are configured in `config/data_paths.py`. Modify if your data files are in a different location.

## Output Files

- Query results are saved to `outputs/query_result_*.json`
- Aggregated data can be exported to `outputs/aggregated_data.csv`

## Development

Tasks are defined in the `tasks/` directory. Progress is tracked in `tasks/progress.md`.

## License

Internal project for Talentica.
