"""
Command and Query Handlers

Handlers implement the business logic for specific commands and queries.
Each handler receives a command/query and uses ports to interact with
external systems while applying business rules.

Pattern: Each command has a corresponding handler.
Example: ImportPowerReadingsCommand -> ImportPowerReadingsHandler
"""
