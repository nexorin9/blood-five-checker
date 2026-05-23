"""Patient data generator for testing."""
import json
import random
from datetime import date, timedelta
from typing import Optional

from blood_checker.models import Patient, BloodType, RhType

# Blood type distribution (approx Chinese population)
ABO_DISTRIBUTION = {
    BloodType.A: 0.28,
    BloodType.B: 0.27,
    BloodType.O: 0.33,
    BloodType.AB: 0.12,
}

RH_DISTRIBUTION = {
    RhType.POSITIVE: 0.99,
    RhType.NEGATIVE: 0.01,
}

DEPARTMENTS = [
    "内科",
    "外科",
    "妇产科",
    "儿科",
    "ICU",
    "急诊科",
    "肿瘤科",
    "血液科",
    "心内科",
    "呼吸科",
]

SURNAMES = [
    "王", "李", "张", "刘", "陈", "杨", "赵", "黄", "周", "吴",
    "徐", "孙", "马", "朱", "胡", "郭", "何", "高", "林", "罗",
]

GIVEN_NAMES = [
    "伟", "芳", "娜", "敏", "静", "丽", "强", "磊", "军", "洋",
    "勇", "艳", "杰", "涛", "明", "超", "秀英", "霞", "平", "刚",
    "桂英", "建华", "志强", "永波", "建国", "艳红", "丽丽", "秀兰",
]

DIAGNOSES = [
    "贫血待查",
    "消化道出血",
    "外伤性出血",
    "产后出血",
    "手术前备血",
    "血液透析",
    "白血病化疗后",
    "骨髓移植后",
    "肝硬化腹水",
    "肺癌根治术后",
]


def choose_blood_type() -> BloodType:
    """Choose blood type based on ABO distribution."""
    r = random.random()
    cumulative = 0.0
    for bt, prob in ABO_DISTRIBUTION.items():
        cumulative += prob
        if r < cumulative:
            return bt
    return BloodType.O


def choose_rh_type() -> RhType:
    """Choose Rh type based on distribution."""
    return RhType.NEGATIVE if random.random() < RH_DISTRIBUTION[RhType.NEGATIVE] else RhType.POSITIVE


def generate_patient_id(index: int) -> str:
    """Generate patient ID."""
    return f"P{str(index).zfill(6)}"


def generate_hospital_id() -> str:
    """Generate hospital admission ID."""
    return f"H{random.randint(10000000, 99999999)}"


def generate_name() -> str:
    """Generate patient name."""
    surname = random.choice(SURNAMES)
    given = random.choice(GIVEN_NAMES)
    return surname + given


def generate_bed_number(department: str) -> str:
    """Generate bed number based on department."""
    floor = random.randint(1, 6)
    room = random.randint(1, 30)
    bed = random.randint(1, 4)
    return f"{floor}{str(room).zfill(2)}-{bed}"


def generate_transfusion_order() -> float:
    """Generate transfusion order volume (ml)."""
    # Common transfusion volumes: 2U, 4U, 6U, 8U (1U ≈ 200ml)
    volumes = [200, 400, 600, 800, 1000, 1200, 1600]
    return float(random.choice(volumes))


def generate_patient(
    index: int,
    include_abnormal: bool = False,
    abnormal_type: Optional[str] = None,
) -> dict:
    """Generate a single patient data.

    Args:
        index: Patient index for ID generation
        include_abnormal: Whether to inject abnormality
        abnormal_type: Type of abnormality ('rare_blood_type', 'no_order')
    """
    patient_id = generate_patient_id(index)
    hospital_id = generate_hospital_id()
    name = generate_name()
    blood_type = choose_blood_type()
    rh_type = choose_rh_type()
    department = random.choice(DEPARTMENTS)
    bed_number = generate_bed_number(department)
    diagnosis = random.choice(DIAGNOSES)

    transfusion_order = generate_transfusion_order()
    if include_abnormal and abnormal_type:
        if abnormal_type == 'rare_blood_type':
            # Force rare blood type (AB + Rh negative is rare)
            blood_type = BloodType.AB
            rh_type = RhType.NEGATIVE
        elif abnormal_type == 'no_order':
            transfusion_order = 0.0

    patient = Patient(
        patient_id=patient_id,
        name=name,
        hospital_id=hospital_id,
        blood_type=blood_type,
        rh_type=rh_type,
        department=department,
        bed_number=bed_number,
        diagnosis=diagnosis,
        transfusion_order=transfusion_order,
    )
    return patient.to_dict()


def generate_patients(
    count: int = 20,
    abnormal_ratio: float = 0.1,
    output_path: Optional[str] = None,
) -> list:
    """Generate multiple patients with some abnormal ones.

    Args:
        count: Total number of patients to generate
        abnormal_ratio: Ratio of abnormal patients (0.0-1.0)
        output_path: If provided, write JSON to this path

    Returns:
        List of patient dictionaries
    """
    abnormal_types = ['rare_blood_type', 'no_order']
    abnormal_count = int(count * abnormal_ratio)
    normal_count = count - abnormal_count

    patients = []

    # Generate normal patients
    for i in range(normal_count):
        patient = generate_patient(i + 1, include_abnormal=False)
        patients.append(patient)

    # Generate abnormal patients
    for i in range(abnormal_count):
        abnormal_type = random.choice(abnormal_types)
        patient = generate_patient(
            normal_count + i + 1,
            include_abnormal=True,
            abnormal_type=abnormal_type,
        )
        patients.append(patient)

    # Shuffle to mix normal and abnormal
    random.shuffle(patients)

    if output_path:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(patients, f, ensure_ascii=False, indent=2)

    return patients


if __name__ == "__main__":
    import os
    # Generate to data/ directory relative to this file
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(script_dir)
    data_dir = os.path.join(project_dir, "data")
    os.makedirs(data_dir, exist_ok=True)

    output_file = os.path.join(data_dir, "patients.json")
    patients = generate_patients(count=20, abnormal_ratio=0.1, output_path=output_file)
    print(f"Generated {len(patients)} patients to {output_file}")

    # Print summary by blood type
    blood_type_counts = {}
    for p in patients:
        bt = p['blood_type']
        blood_type_counts[bt] = blood_type_counts.get(bt, 0) + 1
    print(f"Blood type distribution: {blood_type_counts}")

    rh_counts = {}
    for p in patients:
        rt = p['rh_type']
        rh_counts[rt] = rh_counts.get(rt, 0) + 1
    print(f"Rh type distribution: {rh_counts}")

    zero_order = sum(1 for p in patients if p['transfusion_order'] == 0)
    print(f"Patients with no transfusion order: {zero_order}")