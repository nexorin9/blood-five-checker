"""Tests for blood unit generator."""
import json
import os
import tempfile
from datetime import date, timedelta

import pytest

from blood_checker.blood_unit_generator import (
    generate_blood_bag,
    generate_blood_units,
    generate_expiration_date,
    generate_collection_date,
    choose_blood_type,
    choose_rh_type,
    BloodType,
    RhType,
)


class TestBloodUnitGenerator:
    """Test blood unit generator functions."""

    def test_generate_collection_date(self):
        """Test collection date generation."""
        seed = date(2026, 5, 24)
        coll = generate_collection_date(seed, max_days_ago=10)
        assert seed - timedelta(days=10) <= coll <= seed

    def test_generate_expiration_date(self):
        """Test expiration date generation."""
        coll = date(2026, 5, 1)
        exp = generate_expiration_date(coll, min_days=25, max_days=35)
        assert exp - coll >= timedelta(days=25)
        assert exp - coll <= timedelta(days=35)

    def test_choose_blood_type(self):
        """Test blood type selection."""
        for _ in range(100):
            bt = choose_blood_type()
            assert isinstance(bt, BloodType)

    def test_choose_rh_type(self):
        """Test Rh type selection."""
        for _ in range(100):
            rt = choose_rh_type()
            assert isinstance(rt, RhType)

    def test_generate_blood_bag_normal(self):
        """Test generating a normal blood bag."""
        bag = generate_blood_bag("TEST001", include_abnormal=False)
        assert bag["bag_id"] == "TEST001"
        assert "blood_type" in bag
        assert "rh_type" in bag
        assert bag["volume_ml"] > 0
        assert date.fromisoformat(bag["collection_date"]) < date.fromisoformat(bag["expiration_date"])

    def test_generate_blood_bag_abnormal_expired(self):
        """Test generating an expired blood bag."""
        seed = date(2026, 5, 24)
        bag = generate_blood_bag("TEST002", include_abnormal=True, abnormal_type="expired", seed_date=seed)
        assert bag["bag_id"] == "TEST002"
        # Expired should be past today
        exp_date = date.fromisoformat(bag["expiration_date"])
        assert exp_date < seed

    def test_generate_blood_bag_abnormal_expiring(self):
        """Test generating an expiring-soon blood bag."""
        seed = date(2026, 5, 24)
        bag = generate_blood_bag("TEST003", include_abnormal=True, abnormal_type="expiring", seed_date=seed)
        exp_date = date.fromisoformat(bag["expiration_date"])
        remaining = (exp_date - seed).days
        assert 0 < remaining <= 3

    def test_generate_blood_bag_abnormal_low_volume(self):
        """Test generating a low volume blood bag."""
        bag = generate_blood_bag("TEST004", include_abnormal=True, abnormal_type="low_volume")
        assert 150 <= bag["volume_ml"] < 200

    def test_generate_blood_units_count(self):
        """Test that generated blood units match requested count."""
        units = generate_blood_units(count=15, abnormal_ratio=0.2)
        assert len(units) == 15

    def test_generate_blood_units_abnormal_ratio(self):
        """Test abnormal ratio in generated units."""
        units = generate_blood_units(count=50, abnormal_ratio=0.2, seed_date=date.today())
        seed = date.today()
        expired_or_expiring = [
            u for u in units
            if date.fromisoformat(u["expiration_date"]) <= seed
            or (0 < (date.fromisoformat(u["expiration_date"]) - seed).days <= 3)
        ]
        # With 0.2 ratio, at least some should be near/at expiration
        assert len(expired_or_expiring) >= 1

    def test_generate_blood_units_to_json(self):
        """Test writing blood units to JSON file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
            temp_path = f.name
        try:
            units = generate_blood_units(count=10, output_path=temp_path)
            assert os.path.exists(temp_path)
            with open(temp_path, 'r', encoding='utf-8') as f:
                loaded = json.load(f)
            assert len(loaded) == 10
            assert all("bag_id" in u for u in loaded)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)