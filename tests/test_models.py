"""Tests for data models."""
import pytest
from datetime import date, datetime, timedelta
from blood_checker.models import BloodBag, Patient, CrossMatchResult, BloodType, RhType, StorageCondition


class TestBloodBag:
    """Test BloodBag model."""

    def test_create_valid_blood_bag(self):
        """Test creating a valid blood bag."""
        bag = BloodBag(
            bag_id="BB001",
            blood_type=BloodType.A,
            rh_type=RhType.POSITIVE,
            volume_ml=200.0,
            collection_date=date(2026, 5, 10),
            expiration_date=date(2026, 6, 10),
            manufacturer="红十字会",
        )
        assert bag.bag_id == "BB001"
        assert bag.blood_type == BloodType.A
        assert bag.rh_type == RhType.POSITIVE
        assert bag.volume_ml == 200.0

    def test_empty_bag_id_raises(self):
        """Test that empty bag_id raises ValueError."""
        with pytest.raises(ValueError, match="血袋编号不能为空"):
            BloodBag(
                bag_id="",
                blood_type=BloodType.A,
                rh_type=RhType.POSITIVE,
                volume_ml=200.0,
                collection_date=date(2026, 5, 10),
                expiration_date=date(2026, 6, 10),
            )

    def test_invalid_volume_raises(self):
        """Test that zero or negative volume raises ValueError."""
        with pytest.raises(ValueError, match="血量必须大于0"):
            BloodBag(
                bag_id="BB001",
                blood_type=BloodType.A,
                rh_type=RhType.POSITIVE,
                volume_ml=0,
                collection_date=date(2026, 5, 10),
                expiration_date=date(2026, 6, 10),
            )

    def test_invalid_dates_raises(self):
        """Test that collection_date >= expiration_date raises ValueError."""
        with pytest.raises(ValueError, match="采血日期必须早于有效期"):
            BloodBag(
                bag_id="BB001",
                blood_type=BloodType.A,
                rh_type=RhType.POSITIVE,
                volume_ml=200.0,
                collection_date=date(2026, 6, 10),
                expiration_date=date(2026, 5, 10),
            )

    def test_is_expired(self):
        """Test is_expired method."""
        bag = BloodBag(
            bag_id="BB001",
            blood_type=BloodType.A,
            rh_type=RhType.POSITIVE,
            volume_ml=200.0,
            collection_date=date(2026, 4, 1),
            expiration_date=date(2026, 5, 1),
        )
        assert bag.is_expired(date(2026, 5, 2)) is True
        assert bag.is_expired(date(2026, 4, 30)) is False

    def test_days_until_expiration(self):
        """Test days_until_expiration method."""
        bag = BloodBag(
            bag_id="BB001",
            blood_type=BloodType.A,
            rh_type=RhType.POSITIVE,
            volume_ml=200.0,
            collection_date=date(2026, 4, 1),
            expiration_date=date(2026, 5, 10),
        )
        assert bag.days_until_expiration(date(2026, 5, 5)) == 5

    def test_is_near_expiration(self):
        """Test is_near_expiration method."""
        bag = BloodBag(
            bag_id="BB001",
            blood_type=BloodType.A,
            rh_type=RhType.POSITIVE,
            volume_ml=200.0,
            collection_date=date(2026, 4, 1),
            expiration_date=date(2026, 5, 5),
        )
        assert bag.is_near_expiration(3, date(2026, 5, 3)) is True
        assert bag.is_near_expiration(3, date(2026, 5, 6)) is False

    def test_volume_valid(self):
        """Test volume_valid method."""
        bag = BloodBag(
            bag_id="BB001",
            blood_type=BloodType.A,
            rh_type=RhType.POSITIVE,
            volume_ml=200.0,
            collection_date=date(2026, 4, 1),
            expiration_date=date(2026, 5, 1),
        )
        # 200ml bag, requiring 200ml -> passes
        assert bag.volume_valid(200.0) is True
        # 200ml bag, requiring 230ml with 10% tolerance (min 207ml) -> fails
        assert bag.volume_valid(230.0) is False
        # 200ml bag, requiring 230ml with 15% tolerance (min 195.5ml) -> passes
        assert bag.volume_valid(230.0, tolerance=0.15) is True

    def test_to_dict_and_from_dict(self):
        """Test serialization and deserialization."""
        bag = BloodBag(
            bag_id="BB001",
            blood_type=BloodType.AB,
            rh_type=RhType.NEGATIVE,
            volume_ml=300.0,
            collection_date=date(2026, 5, 1),
            expiration_date=date(2026, 6, 1),
            storage=StorageCondition.FROZEN,
            manufacturer="测试厂商",
        )
        data = bag.to_dict()
        restored = BloodBag.from_dict(data)

        assert restored.bag_id == bag.bag_id
        assert restored.blood_type == bag.blood_type
        assert restored.rh_type == bag.rh_type
        assert restored.volume_ml == bag.volume_ml
        assert restored.storage == bag.storage
        assert restored.manufacturer == bag.manufacturer


class TestPatient:
    """Test Patient model."""

    def test_create_valid_patient(self):
        """Test creating a valid patient."""
        patient = Patient(
            patient_id="P001",
            name="张三",
            hospital_id="H001",
            blood_type=BloodType.A,
            rh_type=RhType.POSITIVE,
            department="血液科",
            bed_number="101床",
            diagnosis="贫血",
            transfusion_order=200.0,
        )
        assert patient.patient_id == "P001"
        assert patient.name == "张三"
        assert patient.blood_type == BloodType.A

    def test_empty_patient_id_raises(self):
        """Test that empty patient_id raises ValueError."""
        with pytest.raises(ValueError, match="患者ID不能为空"):
            Patient(
                patient_id="",
                name="张三",
                hospital_id="H001",
                blood_type=BloodType.A,
                rh_type=RhType.POSITIVE,
            )

    def test_negative_transfusion_order_raises(self):
        """Test that negative transfusion_order raises ValueError."""
        with pytest.raises(ValueError, match="输血医嘱血量不能为负"):
            Patient(
                patient_id="P001",
                name="张三",
                hospital_id="H001",
                blood_type=BloodType.A,
                rh_type=RhType.POSITIVE,
                transfusion_order=-100.0,
            )

    def test_to_dict_and_from_dict(self):
        """Test serialization and deserialization."""
        patient = Patient(
            patient_id="P001",
            name="李四",
            hospital_id="H002",
            blood_type=BloodType.O,
            rh_type=RhType.NEGATIVE,
            department="内科",
            bed_number="202床",
            diagnosis="手术备血",
            transfusion_order=300.0,
        )
        data = patient.to_dict()
        restored = Patient.from_dict(data)

        assert restored.patient_id == patient.patient_id
        assert restored.name == patient.name
        assert restored.hospital_id == patient.hospital_id
        assert restored.blood_type == patient.blood_type
        assert restored.rh_type == patient.rh_type
        assert restored.transfusion_order == patient.transfusion_order


class TestCrossMatchResult:
    """Test CrossMatchResult model."""

    def test_create_compatible_result(self):
        """Test creating a compatible cross-match result."""
        result = CrossMatchResult(
            match_id="M001",
            patient_id="P001",
            bag_id="BB001",
            result="compatible",
            technician="王医生",
        )
        assert result.is_compatible() is True

    def test_create_incompatible_result(self):
        """Test creating an incompatible cross-match result."""
        result = CrossMatchResult(
            match_id="M002",
            patient_id="P001",
            bag_id="BB002",
            result="incompatible",
            technician="王医生",
        )
        assert result.is_compatible() is False

    def test_invalid_result_raises(self):
        """Test that invalid result raises ValueError."""
        with pytest.raises(ValueError, match="配血结果必须为 'compatible' 或 'incompatible'"):
            CrossMatchResult(
                match_id="M003",
                patient_id="P001",
                bag_id="BB003",
                result="unknown",
            )

    def test_to_dict_and_from_dict(self):
        """Test serialization and deserialization."""
        result = CrossMatchResult(
            match_id="M001",
            patient_id="P001",
            bag_id="BB001",
            result="compatible",
            match_time=datetime(2026, 5, 10, 14, 30),
            technician="赵医生",
        )
        data = result.to_dict()
        restored = CrossMatchResult.from_dict(data)

        assert restored.match_id == result.match_id
        assert restored.patient_id == result.patient_id
        assert restored.bag_id == result.bag_id
        assert restored.result == result.result
        assert restored.technician == result.technician