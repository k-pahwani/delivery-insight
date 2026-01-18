# Example Queries

This document provides example queries that demonstrate the capabilities of the Delivery Failure Analysis System.

## Usage

Run any query using:
```bash
python main.py "your question here"
```

## Query Categories

### 1. Root Cause Analysis

**Purpose**: Understand why deliveries failed or were delayed

#### Examples:

```bash
# General failure analysis
python main.py "What are the main causes of delivery failures?"

# City-specific
python main.py "Why were deliveries delayed in Mumbai yesterday?"
python main.py "What caused delivery failures in Delhi last week?"

# Warehouse-specific
python main.py "Explain the top reasons for delivery failures linked to Warehouse 9 in August?"
python main.py "Why is Warehouse 5 having high failure rates?"

# Client-specific
python main.py "Why did client 337 orders fail in the past week?"
python main.py "What are the main issues with client 50's deliveries?"

# Time-specific
python main.py "What caused delays during the morning rush hour?"
python main.py "Why do failures spike on weekends?"
```

### 2. Comparison Analysis

**Purpose**: Compare performance across entities

#### Examples:

```bash
# City comparison
python main.py "Compare delivery failure causes between Mumbai and Delhi last month?"
python main.py "How does Bangalore compare to Chennai in delivery performance?"

# Warehouse comparison
python main.py "Compare Warehouse 9 and Warehouse 10 performance in August"

# Driver comparison
python main.py "Compare top 5 drivers by success rate"
```

### 3. Trend Analysis

**Purpose**: Understand patterns over time

#### Examples:

```bash
# Monthly trends
python main.py "Show me delivery failure trends over the last 3 months"
python main.py "What is the failure rate trend for August?"

# Weekly patterns
python main.py "Show me weekly failure patterns"
python main.py "Which day of the week has the most failures?"

# Hourly patterns
python main.py "What time of day do most delays occur?"
```

### 4. Performance Analysis

**Purpose**: Analyze performance of specific entities

#### Examples:

```bash
# Warehouse performance
python main.py "Show me warehouse 9 performance in August"
python main.py "Which warehouses have the highest failure rates?"

# Driver performance
python main.py "Show me driver 101 performance"
python main.py "Which drivers have the most delays?"

# Client performance
python main.py "Show me client 50's delivery performance"
python main.py "Which clients have the most failed orders?"
```

### 5. External Factors Analysis

**Purpose**: Understand impact of external conditions

#### Examples:

```bash
# Traffic impact
python main.py "What external factors cause the most delays?"
python main.py "How does heavy traffic affect delivery times?"

# Weather impact
python main.py "How does rain affect delivery performance?"
python main.py "What is the impact of fog on deliveries?"

# Event impact
python main.py "What are the likely causes of delivery failures during the festival period, and how should we prepare?"
```

### 6. Predictive/Risk Analysis

**Purpose**: Assess risks and plan for future scenarios

#### Examples:

```bash
# New client onboarding
python main.py "If we onboard Client Y with ~20,000 extra monthly orders, what new failure risks should we expect and how do we mitigate them?"

# Capacity planning
python main.py "What risks should we expect if we increase order volume by 30%?"

# Seasonal planning
python main.py "What should we prepare for during the holiday season?"
```

### 7. General Insights

**Purpose**: Get overall understanding of delivery operations

#### Examples:

```bash
# Overall statistics
python main.py "What is the overall delivery failure rate?"
python main.py "Show me delivery performance summary"

# Top issues
python main.py "What are the top 5 reasons for delivery failures?"
python main.py "Which warehouses need the most attention?"

# Operational insights
python main.py "What operational changes would improve delivery success rate?"
python main.py "What are the biggest bottlenecks in our delivery process?"
```

## Sample Use Cases (From Requirements)

### Use Case 1: City-Specific Delay Analysis
```bash
python main.py "Why were deliveries delayed in Mumbai yesterday?"
```

### Use Case 2: Client-Specific Failure Analysis
```bash
python main.py "Why did client 337 orders fail in the past week?"
```

### Use Case 3: Warehouse-Specific Analysis
```bash
python main.py "Explain the top reasons for delivery failures linked to Warehouse 9 in August?"
```

### Use Case 4: City Comparison
```bash
python main.py "Compare delivery failure causes between Mumbai and Delhi last month?"
```

### Use Case 5: Festival Period Analysis
```bash
python main.py "What are the likely causes of delivery failures during the festival period, and how should we prepare?"
```

### Use Case 6: New Client Onboarding
```bash
python main.py "If we onboard Client Y with ~20,000 extra monthly orders, what new failure risks should we expect and how do we mitigate them?"
```

## Query Tips

1. **Be Specific**: Include specific entities (city names, warehouse IDs, client IDs) for more targeted results
2. **Time Periods**: Use natural language time references:
   - "yesterday", "today", "last week", "last month"
   - "August", "August 2025", "2025-08-15"
3. **Comparisons**: Use words like "compare", "versus", "vs" for comparison queries
4. **Trends**: Use words like "trend", "pattern", "over time" for trend analysis
5. **Performance**: Mention specific entities (warehouse, driver, client) for performance queries

## Output Format

Each query returns:
- **Insight**: Human-readable narrative explanation (2-4 paragraphs)
- **Recommendations**: Numbered list of actionable recommendations
- **Data Summary**: Optional summary statistics

Results are also saved to:
- `outputs/query_result_*.json` (structured data)
- Console output (human-readable format)
