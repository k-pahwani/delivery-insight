# Task 001: Data Aggregation and Integration

## Objective
Build a data aggregation module that combines multi-domain data from all CSV files into a unified dataset for analysis.

## Responsibilities
- Load all 8 CSV files (warehouses, orders, warehouse_logs, fleet_logs, drivers, clients, feedback, external_factors)
- Perform joins: orders ↔ warehouse_logs, orders ↔ fleet_logs, orders ↔ feedback, orders ↔ external_factors
- Link entities: orders → clients, warehouse_logs → warehouses, fleet_logs → drivers
- Handle missing/null values
- Create unified DataFrame with order_id as primary key
- Export aggregated dataset

## Validation Against Requirements
✅ **Aggregate Multi-Domain Data** - Combines orders, fleet logs, warehouse data, external conditions, customer complaints
✅ **Foundation for Analysis** - Provides unified data structure for all downstream tasks

## Output
- Unified DataFrame with all order-related data
- Data ready for root cause analysis and NLP queries

## Files to Create
- `src/data_loader.py`
- `config/data_paths.py`

## Estimated Time
2-3 hours

## Dependencies
- pandas
- python 3.8+
