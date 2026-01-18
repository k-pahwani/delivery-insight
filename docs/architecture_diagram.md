# System Architecture Diagram

## Overview

This document provides a visual representation of the Delivery Failure Analysis System architecture.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                                  │
│                    (Natural Language Queries)                          │
└──────────────────────────────┬──────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────────┐
│              NATURAL LANGUAGE QUERY PROCESSOR                            │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │  QueryIntentAnalyzer (OpenAI)                                    │  │
│  │  - Analyzes query intent                                         │  │
│  │  - Extracts query type (root_cause, comparison, trend, etc.)     │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│                               │                                         │
│                               ▼                                         │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │  EntityExtractor                                                 │  │
│  │  - Extracts cities, warehouses, clients, drivers                  │  │
│  │  - Parses time periods (yesterday, last week, August, etc.)     │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│                               │                                         │
│                               ▼                                         │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │  DataFilter                                                      │  │
│  │  - Applies filters based on extracted entities                   │  │
│  │  - Filters by date range, city, warehouse, client, driver        │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│                               │                                         │
│                               ▼                                         │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │  AnalysisExecutor                                                │  │
│  │  - Routes to appropriate analysis based on query type            │  │
│  │  - Executes root_cause, comparison, trend, performance analysis │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│                               │                                         │
│                               ▼                                         │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │  InsightGenerator (OpenAI)                                      │  │
│  │  - Generates human-readable insights                             │  │
│  │  - Creates actionable recommendations                           │  │
│  └──────────────────────────────────────────────────────────────────┘  │
└──────────────────────────────┬──────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    ROOT CAUSE ANALYSIS ENGINE                            │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │  RootCauseAnalyzer                                               │  │
│  │  - Orchestrates analysis                                         │  │
│  │  - Categorizes root causes                                       │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│                               │                                         │
│        ┌──────────────────────┼──────────────────────┐                 │
│        │                      │                      │                 │
│        ▼                      ▼                      ▼                 │
│  ┌─────────────┐      ┌─────────────┐      ┌─────────────┐          │
│  │ Text        │      │ Correlation │      │ Pattern     │          │
│  │ Processor   │      │ Engine      │      │ Identifier   │          │
│  │             │      │             │      │             │          │
│  │ - Extracts  │      │ - Traffic   │      │ - Top       │          │
│  │   issues    │      │   delays    │      │   failure   │          │
│  │   from      │      │ - Stockout  │      │   reasons    │          │
│  │   notes     │      │   impact    │      │ - High      │          │
│  │ - Sentiment │      │ - Weather   │      │   failure   │          │
│  │   analysis  │      │   delays    │      │   warehouses │          │
│  │             │      │ - Warehouse │      │ - Time       │          │
│  │             │      │   issues    │      │   patterns   │          │
│  └─────────────┘      └─────────────┘      └─────────────┘          │
└──────────────────────────────┬──────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      DATA AGGREGATION LAYER                             │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │  DataAggregator                                                   │  │
│  │  - Loads 8 CSV files                                             │  │
│  │  - Performs joins on order_id and foreign keys                   │  │
│  │  - Creates unified DataFrame                                     │  │
│  │  - Validates data integrity                                      │  │
│  └──────────────────────────────────────────────────────────────────┘  │
└──────────────────────────────┬──────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                          DATA SOURCES                                    │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐                │
│  │ Orders   │  │Warehouse │  │  Fleet   │  │ Drivers  │                │
│  │   CSV    │  │  Logs    │  │  Logs    │  │   CSV    │                │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘                │
│                                                                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐                │
│  │Clients   │  │Feedback  │  │External │  │Warehouses│                │
│  │  CSV     │  │   CSV    │  │ Factors │  │   CSV    │                │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘                │
└──────────────────────────────────────────────────────────────────────────┘
```

## Data Flow Diagram

```
┌─────────────┐
│  CSV Files  │
│  (8 files)  │
└──────┬──────┘
       │
       │ Load & Join
       ▼
┌─────────────────────┐
│ Aggregated DataFrame │
│ (34,641 records)    │
│ (69 columns)        │
└──────┬───────────────┘
       │
       │ Filter by Query
       ▼
┌─────────────────────┐
│ Filtered DataFrame  │
│ (subset of records) │
└──────┬───────────────┘
       │
       │ Analyze
       ▼
┌─────────────────────┐
│ Analysis Results     │
│ (structured data)    │
└──────┬───────────────┘
       │
       │ Generate Insight
       ▼
┌─────────────────────┐
│ Human-Readable      │
│ Insights +          │
│ Recommendations     │
└─────────────────────┘
```

## Component Interaction Sequence

```
User Query
    │
    ▼
┌─────────────────────┐
│ QueryIntentAnalyzer  │──┐
│ (OpenAI)             │  │
└─────────────────────┘  │
    │                    │
    ▼                    │
┌─────────────────────┐  │
│ EntityExtractor     │  │
└─────────────────────┘  │
    │                    │
    ▼                    │
┌─────────────────────┐  │
│ DataFilter          │  │
└─────────────────────┘  │
    │                    │
    ▼                    │
┌─────────────────────┐  │
│ AnalysisExecutor    │──┤
└─────────────────────┘  │
    │                    │
    ▼                    │
┌─────────────────────┐  │
│ RootCauseAnalyzer   │  │
│   ├─ TextProcessor │  │
│   ├─ Correlation    │  │
│   └─ Pattern ID     │  │
└─────────────────────┘  │
    │                    │
    ▼                    │
┌─────────────────────┐  │
│ InsightGenerator    │◄─┘
│ (OpenAI)            │
└─────────────────────┘
    │
    ▼
User Output
```

## Data Model Relationships

```
┌─────────────┐
│   Orders    │ (Primary)
│  order_id   │
└──────┬──────┘
       │
       ├──────────────┬──────────────┬──────────────┐
       │              │              │              │
       ▼              ▼              ▼              ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│ Warehouse   │ │   Fleet     │ │  Feedback    │ │  External   │
│   Logs      │ │   Logs      │ │              │ │  Factors    │
│ order_id    │ │ order_id    │ │ order_id     │ │ order_id    │
└──────┬──────┘ └──────┬──────┘ └──────────────┘ └──────────────┘
       │               │
       ▼               ▼
┌─────────────┐ ┌─────────────┐
│ Warehouses  │ │   Drivers   │
│warehouse_id │ │  driver_id  │
└─────────────┘ └─────────────┘
       │
       ▼
┌─────────────┐
│   Clients   │
│  client_id  │
└─────────────┘
```

## Technology Stack

```
┌─────────────────────────────────────────┐
│         Application Layer               │
│  Python 3.8+                          │
│  - pandas (data manipulation)           │
│  - OpenAI API (NLP)                    │
│  - Standard library (logging, json)     │
└─────────────────────────────────────────┘
                │
                ▼
┌─────────────────────────────────────────┐
│         Data Layer                      │
│  CSV Files (8 sources)                  │
│  Aggregated DataFrame (pandas)          │
└─────────────────────────────────────────┘
                │
                ▼
┌─────────────────────────────────────────┐
│         External Services               │
│  OpenAI API                             │
│  - GPT-3.5-turbo (query understanding) │
│  - GPT-3.5-turbo (insight generation)  │
└─────────────────────────────────────────┘
```

## Output Flow

```
Query Result
    │
    ├──► Console Output (insights + recommendations)
    │
    ├──► JSON File (structured data)
    │    └── outputs/query_result_*.json
    │
    └──► Text File (human-readable)
         └── outputs/use_case_results/use_case_*.txt
```
