"""
Use Cases - Meter Reading Measurements

Represents business workflows:
- Commands (write): ImportPowerReadings, AggregateReadings, etc.
- Queries (read): GetReadingsByDateRange, GetAverageConsumption, etc.
- Handlers: Implement the actual use case logic

Each command has a corresponding handler that orchestrates
domain logic with port interactions.
"""
