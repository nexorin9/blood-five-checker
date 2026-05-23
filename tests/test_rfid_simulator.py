"""Tests for RFID simulator module."""
import json
import os
import sys
from datetime import datetime, timedelta

import pytest

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from blood_checker.rfid_simulator import (
    RfidScanEvent,
    generate_single_scan_event,
    generate_batch_scan_events,
    generate_scan_events_from_bags,
    generate_rfid_events_json,
    generate_device_id,
)


class TestRfidScanEvent:
    """Test RfidScanEvent data model."""

    def test_to_dict(self):
        """Test serialization to dictionary."""
        scan_time = datetime(2026, 5, 24, 10, 30, 0)
        event = RfidScanEvent(
            event_id="EVT2026052410300001",
            bag_id="BB0001",
            scan_time=scan_time,
            device_id="RD-NURSE-001",
            location="三楼护士站-A区",
            operator="N001",
            scan_mode="single",
        )

        result = event.to_dict()

        assert result["event_id"] == "EVT2026052410300001"
        assert result["bag_id"] == "BB0001"
        assert result["scan_time"] == "2026-05-24T10:30:00"
        assert result["device_id"] == "RD-NURSE-001"
        assert result["location"] == "三楼护士站-A区"
        assert result["operator"] == "N001"
        assert result["scan_mode"] == "single"

    def test_from_dict(self):
        """Test deserialization from dictionary."""
        data = {
            "event_id": "EVT2026052410300001",
            "bag_id": "BB0001",
            "scan_time": "2026-05-24T10:30:00",
            "device_id": "RD-NURSE-001",
            "location": "三楼护士站-A区",
            "operator": "N001",
            "scan_mode": "batch",
        }

        event = RfidScanEvent.from_dict(data)

        assert event.event_id == "EVT2026052410300001"
        assert event.bag_id == "BB0001"
        assert event.scan_time == datetime(2026, 5, 24, 10, 30, 0)
        assert event.device_id == "RD-NURSE-001"
        assert event.location == "三楼护士站-A区"
        assert event.operator == "N001"
        assert event.scan_mode == "batch"

    def test_default_scan_mode(self):
        """Test default scan mode is single."""
        event = RfidScanEvent(
            event_id="EVT001",
            bag_id="BB001",
            scan_time=datetime.now(),
            device_id="RD-NURSE-001",
            location="test",
        )
        assert event.scan_mode == "single"


class TestGenerateSingleScanEvent:
    """Test single scan event generation."""

    def test_generates_valid_event(self):
        """Test that generated event has valid structure."""
        event = generate_single_scan_event(bag_id="BB0001")

        assert event.bag_id == "BB0001"
        assert event.event_id.startswith("EVT")
        assert event.device_id.startswith("RD-")
        assert event.location is not None
        assert event.operator is not None
        assert event.scan_mode == "single"

    def test_custom_parameters(self):
        """Test generation with custom parameters."""
        scan_time = datetime(2026, 5, 24, 10, 30, 0)
        event = generate_single_scan_event(
            bag_id="BB0050",
            scan_time=scan_time,
            location="输血科值班室",
            device_id="RD-BLOOD-010",
            operator="N005",
            event_id="CUSTOM-EVT-001",
        )

        assert event.bag_id == "BB0050"
        assert event.event_id == "CUSTOM-EVT-001"
        assert event.scan_time == scan_time
        assert event.location == "输血科值班室"
        assert event.device_id == "RD-BLOOD-010"
        assert event.operator == "N005"


class TestGenerateBatchScanEvents:
    """Test batch scan events generation."""

    def test_generates_multiple_events(self):
        """Test that batch generation creates correct number of events."""
        bag_ids = ["BB0001", "BB0002", "BB0003", "BB0004", "BB0005"]
        base_time = datetime(2026, 5, 24, 10, 0, 0)

        events = generate_batch_scan_events(
            bag_ids=bag_ids,
            base_time=base_time,
            interval_seconds=3,
        )

        assert len(events) == 5
        # All events should share same device_id and location in a batch
        device_ids = {e.device_id for e in events}
        locations = {e.location for e in events}
        assert len(device_ids) == 1
        assert len(locations) == 1

    def test_events_have_incrementing_times(self):
        """Test that events in batch have incrementing scan times."""
        bag_ids = ["BB0001", "BB0002", "BB0003"]
        base_time = datetime(2026, 5, 24, 10, 0, 0)

        events = generate_batch_scan_events(
            bag_ids=bag_ids,
            base_time=base_time,
            interval_seconds=5,
        )

        # Verify times are incrementing
        for i, event in enumerate(events):
            expected_time = base_time + timedelta(seconds=i * 5)
            assert event.scan_time == expected_time

    def test_all_batch_mode(self):
        """Test that all generated events are in batch mode."""
        bag_ids = ["BB0001", "BB0002", "BB0003", "BB0004"]
        events = generate_batch_scan_events(bag_ids=bag_ids)

        assert all(e.scan_mode == "batch" for e in events)


class TestGenerateScanEventsFromBags:
    """Test scan events generation from blood bags list."""

    def test_empty_list(self):
        """Test with empty blood bags list."""
        events = generate_scan_events_from_bags([])
        assert len(events) == 0

    def test_single_bag(self):
        """Test with single blood bag."""
        blood_bags = [{"bag_id": "BB0001", "blood_type": "A"}]
        events = generate_scan_events_from_bags(blood_bags, batch_size=5)

        assert len(events) == 1
        assert events[0].bag_id == "BB0001"

    def test_batch_size_respected(self):
        """Test that batch size is properly respected."""
        blood_bags = [{"bag_id": f"BB{i:04d}"} for i in range(1, 13)]
        events = generate_scan_events_from_bags(blood_bags, batch_size=5)

        # 12 bags with batch_size=5 should create 3 batches (5+5+2)
        # Check that we get 12 events
        assert len(events) == 12

        # Extract unique batch times (events within ~5 seconds of each other are same batch)
        batch_times = set()
        for e in events:
            # Round to nearest minute as batch identifier
            batch_times.add((e.scan_time.year, e.scan_time.month, e.scan_time.day,
                            e.scan_time.hour, e.scan_time.minute))

        # Should have multiple batch times
        assert len(batch_times) >= 2

    def test_bag_id_fallback(self):
        """Test bag_id fallback to bag_code."""
        blood_bags = [{"bag_code": "BB9999"}]
        events = generate_scan_events_from_bags(blood_bags)

        assert len(events) == 1
        assert events[0].bag_id == "BB9999"

    def test_ignores_empty_bag_ids(self):
        """Test that entries with empty bag_id are skipped."""
        blood_bags = [{"bag_id": "BB0001"}, {"bag_id": ""}, {"bag_id": "BB0003"}]
        events = generate_scan_events_from_bags(blood_bags)

        assert len(events) == 2
        bag_ids = [e.bag_id for e in events]
        assert "BB0001" in bag_ids
        assert "BB0003" in bag_ids
        assert "" not in bag_ids


class TestGenerateRfidEventsJson:
    """Test JSON file generation."""

    def test_writes_valid_json(self, tmp_path):
        """Test that JSON file is valid and contains expected data."""
        blood_bags = [{"bag_id": f"BB{i:04d}"} for i in range(1, 6)]
        output_file = tmp_path / "rfid_events.json"

        events = generate_rfid_events_json(
            blood_bags,
            str(output_file),
            batch_size=5,
        )

        assert output_file.exists()

        with open(output_file, 'r', encoding='utf-8') as f:
            loaded = json.load(f)

        assert len(loaded) == 5
        assert all("event_id" in e for e in loaded)
        assert all("bag_id" in e for e in loaded)
        assert all("scan_time" in e for e in loaded)


class TestGenerateDeviceId:
    """Test device ID generation."""

    def test_nurse_location_hint(self):
        """Test device ID with nurse location hint."""
        device_id = generate_device_id("三楼护士站-A区")
        assert device_id.startswith("RD-NURSE-")

    def test_blood_bank_location_hint(self):
        """Test device ID with blood bank location hint."""
        device_id = generate_device_id("输血科值班室")
        assert device_id.startswith("RD-BLOOD-")

    def test_operating_room_location_hint(self):
        """Test device ID with operating room location hint."""
        device_id = generate_device_id("外科楼手术室")
        assert device_id.startswith("RD-OR-")

    def test_random_without_hint(self):
        """Test that without location hint, random prefix is used."""
        prefixes = ["RD-NURSE-", "RD-BLOOD-", "RD-WARD-", "RD-OR-"]
        device_ids = [generate_device_id() for _ in range(20)]
        assert all(any(did.startswith(p) for p in prefixes) for did in device_ids)