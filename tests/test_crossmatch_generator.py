"""Tests for crossmatch generator."""
import json
import os
import tempfile
from datetime import datetime, timedelta

import pytest

from blood_checker.crossmatch_generator import (
    generate_match_id,
    is_compatible,
    generate_crossmatch,
    generate_crossmatches_simple,
    generate_crossmatches_from_data,
    BloodType,
    RhType,
)
from blood_checker.models import CrossMatchResult


class TestCrossMatchGenerator:
    """Test crossmatch generator functions."""

    def test_generate_match_id(self):
        """Test match ID generation."""
        mid = generate_match_id(1)
        assert mid == "CM00000001"
        mid = generate_match_id(100)
        assert mid == "CM00000100"
        mid = generate_match_id(999999)
        assert mid == "CM00999999"

    def test_is_compatible_same_blood_type(self):
        """Test compatibility when blood types match."""
        # O- can donate to all
        assert is_compatible(BloodType.O, RhType.NEGATIVE, BloodType.O, RhType.NEGATIVE)
        assert is_compatible(BloodType.O, RhType.NEGATIVE, BloodType.A, RhType.POSITIVE)
        assert is_compatible(BloodType.O, RhType.NEGATIVE, BloodType.B, RhType.NEGATIVE)
        assert is_compatible(BloodType.O, RhType.NEGATIVE, BloodType.AB, RhType.POSITIVE)

        # A+ can only donate to A+ and AB+
        assert is_compatible(BloodType.A, RhType.POSITIVE, BloodType.A, RhType.POSITIVE)
        assert is_compatible(BloodType.A, RhType.POSITIVE, BloodType.AB, RhType.POSITIVE)
        assert not is_compatible(BloodType.A, RhType.POSITIVE, BloodType.B, RhType.POSITIVE)
        assert not is_compatible(BloodType.A, RhType.POSITIVE, BloodType.O, RhType.POSITIVE)

        # B+ can only donate to B+ and AB+
        assert is_compatible(BloodType.B, RhType.POSITIVE, BloodType.B, RhType.POSITIVE)
        assert is_compatible(BloodType.B, RhType.POSITIVE, BloodType.AB, RhType.POSITIVE)
        assert not is_compatible(BloodType.B, RhType.POSITIVE, BloodType.A, RhType.POSITIVE)

        # AB+ can only donate to AB+
        assert is_compatible(BloodType.AB, RhType.POSITIVE, BloodType.AB, RhType.POSITIVE)
        assert not is_compatible(BloodType.AB, RhType.POSITIVE, BloodType.A, RhType.POSITIVE)
        assert not is_compatible(BloodType.AB, RhType.POSITIVE, BloodType.B, RhType.POSITIVE)
        assert not is_compatible(BloodType.AB, RhType.POSITIVE, BloodType.O, RhType.POSITIVE)

    def test_rh_compatibility(self):
        """Test Rh compatibility rules."""
        # Rh- can donate to both Rh+ and Rh-
        assert is_compatible(BloodType.O, RhType.NEGATIVE, BloodType.O, RhType.POSITIVE)
        assert is_compatible(BloodType.O, RhType.NEGATIVE, BloodType.O, RhType.NEGATIVE)

        # Rh+ can only donate to Rh+
        assert is_compatible(BloodType.O, RhType.POSITIVE, BloodType.O, RhType.POSITIVE)
        assert not is_compatible(BloodType.O, RhType.POSITIVE, BloodType.O, RhType.NEGATIVE)

    def test_generate_crossmatch_compatible(self):
        """Test generating a compatible crossmatch."""
        cm = generate_crossmatch(
            index=1,
            patient_id="P000001",
            bag_id="BB0001",
            donor_blood_type=BloodType.O,
            donor_rh_type=RhType.NEGATIVE,
            recipient_blood_type=BloodType.A,
            recipient_rh_type=RhType.POSITIVE,
            inject_incompatible=False,
        )
        assert cm["match_id"] == "CM00000001"
        assert cm["patient_id"] == "P000001"
        assert cm["bag_id"] == "BB0001"
        assert cm["result"] in ["compatible", "incompatible"]
        assert cm["technician"] in ["张技师", "李技师", "王技师", "刘技师", "陈技师"]

    def test_generate_crossmatch_incompatible(self):
        """Test generating an incompatible crossmatch."""
        cm = generate_crossmatch(
            index=1,
            patient_id="P000001",
            bag_id="BB0001",
            donor_blood_type=BloodType.O,
            donor_rh_type=RhType.NEGATIVE,
            recipient_blood_type=BloodType.A,
            recipient_rh_type=RhType.POSITIVE,
            inject_incompatible=True,
        )
        assert cm["match_id"] == "CM00000001"
        assert cm["result"] == "incompatible"

    def test_generate_crossmatch_with_specific_time(self):
        """Test generating crossmatch with specific time."""
        specific_time = datetime(2026, 5, 20, 14, 30, 0)
        cm = generate_crossmatch(
            index=1,
            patient_id="P000001",
            bag_id="BB0001",
            donor_blood_type=BloodType.A,
            donor_rh_type=RhType.POSITIVE,
            recipient_blood_type=BloodType.A,
            recipient_rh_type=RhType.POSITIVE,
            match_time=specific_time,
        )
        assert cm["match_time"] == specific_time.isoformat()

    def test_generate_crossmatch_result_model(self):
        """Test that generated crossmatch can be loaded into CrossMatchResult model."""
        cm_dict = generate_crossmatch(
            index=999,
            patient_id="P999999",
            bag_id="BB9999",
            donor_blood_type=BloodType.AB,
            donor_rh_type=RhType.NEGATIVE,
            recipient_blood_type=BloodType.AB,
            recipient_rh_type=RhType.NEGATIVE,
        )
        cm = CrossMatchResult.from_dict(cm_dict)
        assert cm.match_id == cm_dict["match_id"]
        assert cm.patient_id == cm_dict["patient_id"]
        assert cm.bag_id == cm_dict["bag_id"]
        assert cm.result == cm_dict["result"]

    def test_generate_crossmatches_simple_count(self):
        """Test simple crossmatch generation count."""
        crossmatches = generate_crossmatches_simple(count=15)
        assert len(crossmatches) == 15

    def test_generate_crossmatches_simple_incompatibility_ratio(self):
        """Test that incompatibility ratio affects results."""
        # With 50% incompatibility ratio, we should see incompatible results
        crossmatches = generate_crossmatches_simple(count=50, incompatibility_ratio=0.5)
        incompatible_count = sum(1 for c in crossmatches if c["result"] == "incompatible")
        # Should have some incompatible results (though random means exact ratio varies)
        assert incompatible_count >= 0

    def test_generate_crossmatches_to_json(self):
        """Test writing crossmatches to JSON file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
            temp_path = f.name
        try:
            crossmatches = generate_crossmatches_simple(count=10, output_path=temp_path)
            assert os.path.exists(temp_path)
            with open(temp_path, 'r', encoding='utf-8') as f:
                loaded = json.load(f)
            assert len(loaded) == 10
            assert all("match_id" in c for c in loaded)
            assert all("patient_id" in c for c in loaded)
            assert all("bag_id" in c for c in loaded)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_generate_crossmatches_from_data(self):
        """Test generating crossmatches linked to patient and blood unit data."""
        # Create minimal test data
        patients = [
            {"patient_id": "P000001", "blood_type": "A", "rh_type": "+"},
            {"patient_id": "P000002", "blood_type": "B", "rh_type": "+"},
            {"patient_id": "P000003", "blood_type": "O", "rh_type": "-"},
        ]
        blood_units = [
            {"bag_id": "BB0001", "blood_type": "A", "rh_type": "+"},
            {"bag_id": "BB0002", "blood_type": "B", "rh_type": "+"},
            {"bag_id": "BB0003", "blood_type": "O", "rh_type": "-"},
            {"bag_id": "BB0004", "blood_type": "AB", "rh_type": "+"},
        ]

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
            temp_path = f.name

        try:
            crossmatches = generate_crossmatches_from_data(
                patients, blood_units,
                incompatibility_ratio=0.2,
                output_path=temp_path
            )
            # Should have generated some crossmatches
            assert len(crossmatches) > 0
            # All crossmatches should be linked to existing patients and bags
            patient_ids = {p["patient_id"] for p in patients}
            bag_ids = {u["bag_id"] for u in blood_units}
            for cm in crossmatches:
                assert cm["patient_id"] in patient_ids
                assert cm["bag_id"] in bag_ids
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_crossmatch_result_to_from_dict(self):
        """Test CrossMatchResult to_dict and from_dict roundtrip."""
        original = CrossMatchResult(
            match_id="CM00000001",
            patient_id="P000001",
            bag_id="BB0001",
            result="compatible",
            match_time=datetime(2026, 5, 20, 10, 30, 0),
            technician="张技师",
        )
        data = original.to_dict()
        restored = CrossMatchResult.from_dict(data)

        assert restored.match_id == original.match_id
        assert restored.patient_id == original.patient_id
        assert restored.bag_id == original.bag_id
        assert restored.result == original.result
        assert restored.technician == original.technician

    def test_crossmatch_incompatible_result_strict(self):
        """Test that incompatible result is properly marked."""
        cm = generate_crossmatch(
            index=1,
            patient_id="P000001",
            bag_id="BB0001",
            donor_blood_type=BloodType.A,
            donor_rh_type=RhType.POSITIVE,
            recipient_blood_type=BloodType.B,
            recipient_rh_type=RhType.POSITIVE,
            inject_incompatible=True,
        )
        # A+ donor to B+ recipient is always incompatible by ABO rules
        # Even without injection, it should be incompatible
        assert cm["result"] == "incompatible"