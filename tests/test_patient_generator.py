"""Tests for patient generator."""
import json
import os
import tempfile
from datetime import date

import pytest

from blood_checker.patient_generator import (
    generate_patient,
    generate_patients,
    generate_patient_id,
    generate_hospital_id,
    generate_name,
    choose_blood_type,
    choose_rh_type,
    BloodType,
    RhType,
)


class TestPatientGenerator:
    """Test patient generator functions."""

    def test_generate_patient_id(self):
        """Test patient ID generation."""
        pid = generate_patient_id(1)
        assert pid == "P000001"
        pid = generate_patient_id(100)
        assert pid == "P000100"

    def test_generate_hospital_id(self):
        """Test hospital ID generation."""
        hid = generate_hospital_id()
        assert hid.startswith("H")
        assert len(hid) == 9

    def test_generate_name(self):
        """Test name generation."""
        name = generate_name()
        assert len(name) >= 2
        assert name[0] in [
            "王", "李", "张", "刘", "陈", "杨", "赵", "黄", "周", "吴",
            "徐", "孙", "马", "朱", "胡", "郭", "何", "高", "林", "罗",
        ]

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

    def test_generate_patient_normal(self):
        """Test generating a normal patient."""
        patient = generate_patient(1, include_abnormal=False)
        assert patient["patient_id"] == "P000001"
        assert "blood_type" in patient
        assert "rh_type" in patient
        assert "name" in patient
        assert "hospital_id" in patient
        assert patient["transfusion_order"] > 0

    def test_generate_patient_abnormal_rare_blood_type(self):
        """Test generating a patient with rare blood type."""
        patient = generate_patient(2, include_abnormal=True, abnormal_type="rare_blood_type")
        assert patient["blood_type"] == "AB"
        assert patient["rh_type"] == "-"
        assert patient["transfusion_order"] > 0

    def test_generate_patient_abnormal_no_order(self):
        """Test generating a patient with no transfusion order."""
        patient = generate_patient(3, include_abnormal=True, abnormal_type="no_order")
        assert patient["transfusion_order"] == 0.0

    def test_generate_patients_count(self):
        """Test that generated patients match requested count."""
        patients = generate_patients(count=15, abnormal_ratio=0.2)
        assert len(patients) == 15

    def test_generate_patients_abnormal_ratio(self):
        """Test abnormal ratio in generated patients."""
        patients = generate_patients(count=50, abnormal_ratio=0.1)
        zero_order = sum(1 for p in patients if p["transfusion_order"] == 0)
        # With 0.1 ratio, at least some should have zero order
        assert zero_order >= 1

    def test_generate_patients_to_json(self):
        """Test writing patients to JSON file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
            temp_path = f.name
        try:
            patients = generate_patients(count=10, output_path=temp_path)
            assert os.path.exists(temp_path)
            with open(temp_path, 'r', encoding='utf-8') as f:
                loaded = json.load(f)
            assert len(loaded) == 10
            assert all("patient_id" in p for p in loaded)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_patient_data_model_integration(self):
        """Test that generated patient can be loaded into Patient model."""
        from blood_checker.models import Patient
        patient_dict = generate_patient(999, include_abnormal=False)
        patient = Patient.from_dict(patient_dict)
        assert patient.patient_id == patient_dict["patient_id"]
        assert patient.name == patient_dict["name"]
        assert patient.blood_type.value == patient_dict["blood_type"]