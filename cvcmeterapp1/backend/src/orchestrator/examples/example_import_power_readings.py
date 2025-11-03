"""
Example: Import Power Readings from CSV Test File

This script demonstrates how to use the ImportPowerReadingsUseCase to import
power readings from a CSV file (perfil1-test.csv).

Architecture:
1. Create a PowerReadingCSVAdapter (inbound adapter)
2. Create an ImportPowerReadingsHandler (use case)
3. Create an ImportPowerReadingsCommand (command)
4. Execute the handler with the command
5. Process the result

This is a complete, runnable example showing:
- Async/await patterns
- Port-based architecture
- Clean separation of concerns
- Error handling
"""

import asyncio
import logging
import sys
from pathlib import Path

# Add src directory to path for imports
src_dir = Path(__file__).parent.parent.parent.absolute()
print("Root dir is: ", src_dir)
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Import at module level (now sys.path is set)
from adapters.inbound.power_reading_csv_adapter import PowerReadingCSVAdapter
from hexagon_readings.application.use_cases.handlers.import_power_readings_handler import (
    ImportPowerReadingsHandler,
)
from hexagon_readings.application.use_cases.commands.import_power_readings_command import (
    ImportPowerReadingsCommand,
)


async def main():
    """
    Main entry point for the example.

    Flow:
    1. Define the path to the CSV file
    2. Create the CSV adapter
    3. Create the import handler
    4. Execute the import command
    5. Display results
    """

    # ============================================================================
    # SETUP: Create adapters and handler
    # ============================================================================

    # Define path to test CSV file
    csv_file = Path(__file__).parent.parent.parent / "hexagon_readings/application/testsourcefiles/perfil1-test.csv"

    if not csv_file.exists():
        logger.error(f"CSV file not found: {csv_file}")
        return

    logger.info(f"Importing power readings from: {csv_file}")

    # ============================================================================
    # CREATE ADAPTER
    # ============================================================================

    # Create the CSV adapter (implements PowerReadingInputPort)
    csv_adapter = PowerReadingCSVAdapter(
        file_path=str(csv_file),
        encoding="utf-8",
        timeout=30.0,
    )
    logger.info("Created PowerReadingCSVAdapter")

    # ============================================================================
    # CREATE USE CASE HANDLER
    # ============================================================================

    # Create the import handler (use case) with the adapter
    import_handler = ImportPowerReadingsHandler(input_port=csv_adapter)
    logger.info("Created ImportPowerReadingsHandler")

    # ============================================================================
    # CREATE AND EXECUTE COMMAND
    # ============================================================================

    # Create the import command
    command = ImportPowerReadingsCommand(
        file_path=str(csv_file),
        batch_size=500,  # Process 500 readings per batch
        verbose=True,    # Enable detailed logging
        max_readings=None,  # Import all readings (remove limit)
    )

    logger.info(f"Executing command: {command}")

    # Execute the handler
    result = await import_handler.handle(command)

    # ============================================================================
    # DISPLAY RESULTS
    # ============================================================================

    print("\n" + "=" * 70)
    print("IMPORT RESULTS")
    print("=" * 70)
    print(f"Total readings:       {result.total_readings}")
    print(f"Successful:           {result.successful_readings}")
    print(f"Failed:               {result.failed_readings}")
    print(f"Success:              {result.is_success}")

    if result.errors:
        print("\n" + "-" * 70)
        print("ERRORS")
        print("-" * 70)
        for error in result.errors[:10]:  # Show first 10 errors
            print(f"  - {error}")
        if len(result.errors) > 10:
            print(f"  ... and {len(result.errors) - 10} more errors")

    print("=" * 70 + "\n")

    return result


async def example_single_reads():
    """
    Alternative example using single reads instead of batch reads.

    Single reads are simpler but slower. Use when:
    - Processing large streams (memory pressure)
    - Real-time processing (low latency)
    - Debugging individual readings

    Batch reads are faster. Use when:
    - Bulk import (high throughput)
    - Aggregation (batch processing)
    - Database writes (batch insert)
    """

    from adapters.inbound.power_reading_csv_adapter import PowerReadingCSVAdapter
    from hexagon_readings.application.use_cases.handlers.import_power_readings_handler import (
        ImportPowerReadingsHandler,
    )
    from hexagon_readings.application.use_cases.commands.import_power_readings_command import (
        ImportPowerReadingsCommand,
    )

    csv_file = Path(__file__).parent.parent.parent / "hexagon_readings/application/testsourcefiles/perfil1-test.csv"

    csv_adapter = PowerReadingCSVAdapter(file_path=str(csv_file))
    import_handler = ImportPowerReadingsHandler(input_port=csv_adapter)

    # Use batch_size=1 to process readings one at a time
    command = ImportPowerReadingsCommand(
        file_path=str(csv_file),
        batch_size=1,  # Single reads
        verbose=False,
        max_readings=10,  # Just import first 10 for demo
    )

    logger.info("Running single-read example (batch_size=1)")
    result = await import_handler.handle(command)

    logger.info(f"Result: {result}")


async def example_with_limit():
    """
    Example: Import with reading limit.

    Useful for:
    - Testing (import only first N readings)
    - Sampling (import every Nth reading)
    - Preview (check data before full import)
    """

    from adapters.inbound.power_reading_csv_adapter import PowerReadingCSVAdapter
    from hexagon_readings.application.use_cases.handlers.import_power_readings_handler import (
        ImportPowerReadingsHandler,
    )
    from hexagon_readings.application.use_cases.commands.import_power_readings_command import (
        ImportPowerReadingsCommand,
    )

    csv_file = Path(__file__).parent.parent.parent / "hexagon_readings/application/testsourcefiles/perfil1-test.csv"

    csv_adapter = PowerReadingCSVAdapter(file_path=str(csv_file))
    import_handler = ImportPowerReadingsHandler(input_port=csv_adapter)

    # Import only first 100 readings for preview
    command = ImportPowerReadingsCommand(
        file_path=str(csv_file),
        batch_size=100,
        verbose=True,
        max_readings=100,  # Limit to first 100
    )

    logger.info("Running limited import example (max_readings=100)")
    result = await import_handler.handle(command)

    logger.info(f"Imported {result.successful_readings} of 100 readings")


if __name__ == "__main__":
    logger.info("Starting Import Power Readings Example")
    logger.info("=" * 70)

    # Run the main example
    result = asyncio.run(main())
    #result = asyncio.run(example_single_reads())
    print ("RESULT IS: ",result)

    if result and result.is_success:
        logger.info("✓ Import completed successfully")
        sys.exit(0)
    else:
        logger.warning("✗ Import completed with errors")
        sys.exit(1)

    # Uncomment to run alternative examples:
    #asyncio.run(example_single_reads())
    #asyncio.run(example_with_limit())
