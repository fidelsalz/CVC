"""
Infrastructure Layer - Cross-Cutting Concerns

Manages system-wide infrastructure that all other layers depend on:
- config: Configuration management (environment, settings)
- logging: Centralized logging setup
- migrations: Database schema versioning

This layer is owned by the Infrastructure Agent and is used by all other layers.
Infrastructure code has NO business logic - purely technical setup.
"""

__version__ = "1.0.0"
__author__ = "Infrastructure Agent"
