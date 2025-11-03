"""
Configuration Management

Handles application configuration from multiple sources:
- Environment variables
- .env files
- config.yaml or config.json
- Default values

All configuration is loaded during application startup
and passed to other layers via dependency injection.
"""
