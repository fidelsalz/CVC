"""
Orchestrator Layer - Application Assembly and Wiring

This layer:
1. Instantiates all adapters (CSV, Database, Cache, etc.)
2. Initializes both hexagons with injected dependencies
3. Handles application startup and shutdown
4. Manages dependency injection and composition

The orchestrator knows about all other layers but is the only layer
that imports from adapters. It's the "glue" that holds everything together.

Modules:
- dependency_injection: Factory functions for creating instances
- composition_root: Bootstrap logic, main entry points
- examples: Runnable examples demonstrating usage
"""

__version__ = "1.0.0"
__author__ = "Orchestrator Agent"
