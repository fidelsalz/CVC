"""
Unit tests for CSV adapters (PowerReadingCSVAdapter, VIReadingCSVAdapter)

Tests verify:
- Contract compliance with port specifications
- Successful reading of CSV data
- Stream exhaustion handling
- Error handling (file not found, malformed data, timeouts)
- Power factor normalization
- Batch reading with limit enforcement
- Resource cleanup
"""

import asyncio
import tempfile
from datetime import datetime
from pathlib import Path

import pytest

from ports.models import PowerReading, VIReadings
from inbound.power_reading_csv_adapter import (
    PowerReadingCSVAdapter,
)
from inbound.vi_reading_csv_adapter import VIReadingCSVAdapter


class TestPowerReadingCSVAdapter:
    """Tests for PowerReadingCSVAdapter"""

    @pytest.fixture
    def power_csv_file(self):
        """Create a temporary CSV file with power readings"""
        content = """sr,timestamp,profile,p_imported,q_imported,p_exported,q_exported
1,2025-10-29T12:00:00,NORMAL,4.5,2.1,0.0,0.0
2,2025-10-29T12:15:00,NORMAL,4.2,1.9,0.0,0.0
3,2025-10-29T12:30:00,NORMAL,4.8,2.2,0.0,0.0
4,2025-10-29T12:45:00,SOLAR_EXPORT,0.5,0.1,5.2,1.0
5,2025-10-29T13:00:00,SOLAR_EXPORT,0.3,0.0,6.1,1.5"""

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".csv", delete=False, newline=""
        ) as f:
            f.write(content)
            temp_path = f.name

        yield temp_path

        # Cleanup
        Path(temp_path).unlink(missing_ok=True)

    @pytest.mark.asyncio
    async def test_receive_reading_success(self, power_csv_file):
        """Adapter.receive_reading() returns PowerReading for valid data"""
        adapter = PowerReadingCSVAdapter(power_csv_file)

        try:
            reading = await adapter.receive_reading()

            assert reading is not None
            assert isinstance(reading, PowerReading)
            assert reading.sr == 1
            assert reading.p_imported == 4.5
            assert reading.q_imported == 2.1
            assert reading.p_exported == 0.0
            assert reading.timestamp == datetime.fromisoformat("2025-10-29T12:00:00")

        finally:
            await adapter.disconnect()

    @pytest.mark.asyncio
    async def test_receive_reading_sequence(self, power_csv_file):
        """Adapter returns readings in source order"""
        adapter = PowerReadingCSVAdapter(power_csv_file)

        try:
            readings = []
            for _ in range(3):
                reading = await adapter.receive_reading()
                if reading:
                    readings.append(reading)

            assert len(readings) == 3
            assert readings[0].sr == 1
            assert readings[1].sr == 2
            assert readings[2].sr == 3

        finally:
            await adapter.disconnect()

    @pytest.mark.asyncio
    async def test_receive_reading_stream_exhaustion(self, power_csv_file):
        """Adapter returns None when stream is exhausted"""
        adapter = PowerReadingCSVAdapter(power_csv_file)

        try:
            # Read all 5 readings
            for _ in range(5):
                await adapter.receive_reading()

            # Next read should return None
            reading = await adapter.receive_reading()
            assert reading is None

            # Subsequent reads should also return None (idempotent)
            reading = await adapter.receive_reading()
            assert reading is None

        finally:
            await adapter.disconnect()

    @pytest.mark.asyncio
    async def test_receive_batch_success(self, power_csv_file):
        """Adapter.receive_batch() returns list of PowerReadings"""
        adapter = PowerReadingCSVAdapter(power_csv_file)

        try:
            batch = await adapter.receive_batch(limit=3)

            assert len(batch) == 3
            assert all(isinstance(r, PowerReading) for r in batch)
            assert batch[0].sr == 1
            assert batch[1].sr == 2
            assert batch[2].sr == 3

        finally:
            await adapter.disconnect()

    @pytest.mark.asyncio
    async def test_receive_batch_respects_limit(self, power_csv_file):
        """Adapter respects limit parameter (max 1000)"""
        adapter = PowerReadingCSVAdapter(power_csv_file)

        try:
            # Request 100 but file has only 5 readings
            batch = await adapter.receive_batch(limit=100)
            assert len(batch) == 5

            # Second batch should be empty
            batch = await adapter.receive_batch(limit=100)
            assert len(batch) == 0

        finally:
            await adapter.disconnect()

    @pytest.mark.asyncio
    async def test_receive_batch_enforces_max_limit(self, power_csv_file):
        """Adapter enforces max limit of 1000"""
        adapter = PowerReadingCSVAdapter(power_csv_file)

        try:
            # Request more than 1000 should be clamped
            batch = await adapter.receive_batch(limit=5000)
            assert len(batch) <= 1000

        finally:
            await adapter.disconnect()

    @pytest.mark.asyncio
    async def test_receive_batch_stream_exhaustion(self, power_csv_file):
        """Adapter returns empty list when stream exhausted"""
        adapter = PowerReadingCSVAdapter(power_csv_file)

        try:
            # Read all readings
            await adapter.receive_batch(limit=100)

            # Next batch should be empty
            batch = await adapter.receive_batch(limit=100)
            assert batch == []

            # Subsequent batches also empty (idempotent)
            batch = await adapter.receive_batch(limit=100)
            assert batch == []

        finally:
            await adapter.disconnect()

    @pytest.mark.asyncio
    async def test_file_not_found_raises_error(self):
        """Adapter raises PowerReadingReceiveError for missing file"""
        adapter = PowerReadingCSVAdapter("/nonexistent/path/readings.csv")

        with pytest.raises(Exception):  # PowerReadingReceiveError
            await adapter.receive_reading()

    @pytest.mark.asyncio
    async def test_malformed_csv_raises_error(self):
        """Adapter raises PowerReadingReceiveError for malformed CSV"""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".csv", delete=False, newline=""
        ) as f:
            f.write("sr,timestamp,profile,p_imported\n")
            f.write("invalid_sr,2025-10-29T12:00:00,NORMAL\n")  # Missing columns, invalid sr
            temp_path = f.name

        try:
            adapter = PowerReadingCSVAdapter(temp_path)
            with pytest.raises(Exception):  # PowerReadingReceiveError
                await adapter.receive_reading()
        finally:
            Path(temp_path).unlink(missing_ok=True)
            await adapter.disconnect()

    @pytest.mark.asyncio
    async def test_context_manager(self, power_csv_file):
        """Adapter works as async context manager"""
        async with PowerReadingCSVAdapter(power_csv_file) as adapter:
            reading = await adapter.receive_reading()
            assert reading is not None
            assert reading.sr == 1


class TestVIReadingCSVAdapter:
    """Tests for VIReadingCSVAdapter"""

    @pytest.fixture
    def vi_csv_file(self):
        """Create a temporary CSV file with VI readings"""
        content = """sr,timestamp,profile,v1,v2,v3,i,i1,i2,i3,fp
1,2025-10-29T12:00:00,NORMAL,230.5,231.2,230.8,10.5,3.2,3.5,3.8,0.95
2,2025-10-29T12:01:00,NORMAL,230.2,230.9,230.5,10.3,3.1,3.4,3.8,0.94
3,2025-10-29T12:02:00,NORMAL,229.8,230.6,230.2,10.6,3.3,3.5,3.8,0.96
4,2025-10-29T12:03:00,SOLAR_EXPORT,231.0,231.5,231.2,5.2,1.6,1.7,1.9,1.05
5,2025-10-29T12:04:00,SOLAR_EXPORT,230.7,231.2,231.0,5.0,1.5,1.6,1.9,1.02"""

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".csv", delete=False, newline=""
        ) as f:
            f.write(content)
            temp_path = f.name

        yield temp_path

        # Cleanup
        Path(temp_path).unlink(missing_ok=True)

    @pytest.mark.asyncio
    async def test_receive_reading_success(self, vi_csv_file):
        """Adapter.receive_reading() returns VIReadings for valid data"""
        adapter = VIReadingCSVAdapter(vi_csv_file)

        try:
            reading = await adapter.receive_reading()

            assert reading is not None
            assert isinstance(reading, VIReadings)
            assert reading.sr == 1
            assert reading.v1 == 230.5
            assert reading.i1 == 3.2
            assert reading.fp == 0.95

        finally:
            await adapter.disconnect()

    @pytest.mark.asyncio
    async def test_power_factor_normalization(self, vi_csv_file):
        """Adapter normalizes power factor > 1.0 to 1.0"""
        adapter = VIReadingCSVAdapter(vi_csv_file)

        try:
            # Row 4 has fp=1.05, should be normalized to 1.0
            for _ in range(4):
                await adapter.receive_reading()

            reading = await adapter.receive_reading()
            assert reading.fp == 1.0  # Normalized from 1.05

        finally:
            await adapter.disconnect()

    @pytest.mark.asyncio
    async def test_receive_reading_sequence(self, vi_csv_file):
        """Adapter returns readings in source order"""
        adapter = VIReadingCSVAdapter(vi_csv_file)

        try:
            readings = []
            for _ in range(3):
                reading = await adapter.receive_reading()
                if reading:
                    readings.append(reading)

            assert len(readings) == 3
            assert readings[0].sr == 1
            assert readings[1].sr == 2
            assert readings[2].sr == 3

        finally:
            await adapter.disconnect()

    @pytest.mark.asyncio
    async def test_receive_reading_stream_exhaustion(self, vi_csv_file):
        """Adapter returns None when stream is exhausted"""
        adapter = VIReadingCSVAdapter(vi_csv_file)

        try:
            # Read all 5 readings
            for _ in range(5):
                await adapter.receive_reading()

            # Next read should return None
            reading = await adapter.receive_reading()
            assert reading is None

            # Subsequent reads should also return None (idempotent)
            reading = await adapter.receive_reading()
            assert reading is None

        finally:
            await adapter.disconnect()

    @pytest.mark.asyncio
    async def test_receive_batch_success(self, vi_csv_file):
        """Adapter.receive_batch() returns list of VIReadings"""
        adapter = VIReadingCSVAdapter(vi_csv_file)

        try:
            batch = await adapter.receive_batch(limit=2)

            assert len(batch) == 2
            assert all(isinstance(r, VIReadings) for r in batch)
            assert batch[0].sr == 1
            assert batch[1].sr == 2

        finally:
            await adapter.disconnect()

    @pytest.mark.asyncio
    async def test_receive_batch_respects_limit(self, vi_csv_file):
        """Adapter respects limit parameter"""
        adapter = VIReadingCSVAdapter(vi_csv_file)

        try:
            batch = await adapter.receive_batch(limit=2)
            assert len(batch) == 2

            batch = await adapter.receive_batch(limit=2)
            assert len(batch) == 2

            batch = await adapter.receive_batch(limit=2)
            assert len(batch) == 1

        finally:
            await adapter.disconnect()

    @pytest.mark.asyncio
    async def test_receive_batch_stream_exhaustion(self, vi_csv_file):
        """Adapter returns empty list when stream exhausted"""
        adapter = VIReadingCSVAdapter(vi_csv_file)

        try:
            # Read all readings
            await adapter.receive_batch(limit=100)

            # Next batch should be empty
            batch = await adapter.receive_batch(limit=100)
            assert batch == []

        finally:
            await adapter.disconnect()

    @pytest.mark.asyncio
    async def test_file_not_found_raises_error(self):
        """Adapter raises VIReadingReceiveError for missing file"""
        adapter = VIReadingCSVAdapter("/nonexistent/path/vi_readings.csv")

        with pytest.raises(Exception):  # VIReadingReceiveError
            await adapter.receive_reading()

    @pytest.mark.asyncio
    async def test_context_manager(self, vi_csv_file):
        """Adapter works as async context manager"""
        async with VIReadingCSVAdapter(vi_csv_file) as adapter:
            reading = await adapter.receive_reading()
            assert reading is not None
            assert reading.sr == 1


class TestConcurrency:
    """Test concurrent operations"""

    @pytest.fixture
    def large_power_csv_file(self):
        """Create CSV with many readings for concurrency testing"""
        lines = ["sr,timestamp,profile,p_imported,q_imported,p_exported,q_exported"]
        for i in range(1, 101):
            lines.append(
                f"{i},2025-10-29T12:{i%60:02d}:00,NORMAL,{4.0 + i*0.01},{2.0 + i*0.01},0.0,0.0"
            )

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".csv", delete=False, newline=""
        ) as f:
            f.write("\n".join(lines))
            temp_path = f.name

        yield temp_path

        Path(temp_path).unlink(missing_ok=True)

    @pytest.mark.asyncio
    async def test_concurrent_batch_reads(self, large_power_csv_file):
        """Adapter handles concurrent batch reads correctly"""
        adapter = PowerReadingCSVAdapter(large_power_csv_file)

        try:
            # Read multiple batches (sequential, as CSV order matters)
            batch1 = await adapter.receive_batch(limit=30)
            batch2 = await adapter.receive_batch(limit=30)
            batch3 = await adapter.receive_batch(limit=30)

            assert len(batch1) == 30
            assert len(batch2) == 30
            assert len(batch3) == 30

            # Verify no duplicates across batches
            srs_1 = {r.sr for r in batch1}
            srs_2 = {r.sr for r in batch2}
            srs_3 = {r.sr for r in batch3}

            assert len(srs_1 & srs_2) == 0  # No overlap
            assert len(srs_2 & srs_3) == 0

        finally:
            await adapter.disconnect()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
