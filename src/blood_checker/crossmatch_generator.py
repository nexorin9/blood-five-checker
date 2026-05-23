"""Cross-match data generator for testing."""
import json
import random
from datetime import date, datetime, timedelta
from typing import Optional, List

from blood_checker.models import CrossMatchResult, BloodType, RhType


# Cross-match compatibility rules based on blood types
# Donor -> Recipient compatibility
ABO_COMPATIBILITY = {
    BloodType.O: [BloodType.O, BloodType.A, BloodType.B, BloodType.AB],  # O can donate to all
    BloodType.A: [BloodType.A, BloodType.AB],  # A can donate to A and AB
    BloodType.B: [BloodType.B, BloodType.AB],  # B can donate to B and AB
    BloodType.AB: [BloodType.AB],  # AB can only donate to AB
}

RH_COMPATIBILITY = {
    RhType.NEGATIVE: [RhType.NEGATIVE, RhType.POSITIVE],  # Rh- can donate to both
    RhType.POSITIVE: [RhType.POSITIVE],  # Rh+ can only donate to Rh+
}


def is_compatible(donor_blood_type: BloodType, donor_rh_type: RhType,
                  recipient_blood_type: BloodType, recipient_rh_type: RhType) -> bool:
    """Check if donor is compatible with recipient.

    Args:
        donor_blood_type: Donor's ABO blood type
        donor_rh_type: Donor's Rh type
        recipient_blood_type: Recipient's ABO blood type
        recipient_rh_type: Recipient's Rh type

    Returns:
        True if compatible, False otherwise
    """
    # Check ABO compatibility
    if recipient_blood_type not in ABO_COMPATIBILITY.get(donor_blood_type, []):
        return False
    # Check Rh compatibility
    if recipient_rh_type not in RH_COMPATIBILITY.get(donor_rh_type, []):
        return False
    return True


def generate_match_id(index: int) -> str:
    """Generate cross-match ID."""
    return f"CM{str(index).zfill(8)}"


def generate_crossmatch(
    index: int,
    patient_id: str,
    bag_id: str,
    donor_blood_type: BloodType,
    donor_rh_type: RhType,
    recipient_blood_type: BloodType,
    recipient_rh_type: RhType,
    inject_incompatible: bool = False,
    match_time: Optional[datetime] = None,
) -> dict:
    """Generate a single cross-match result.

    Args:
        index: Match index for ID generation
        patient_id: Patient ID
        bag_id: Blood bag ID
        donor_blood_type: Donor's ABO blood type
        donor_rh_type: Donor's Rh type
        recipient_blood_type: Patient's ABO blood type
        recipient_rh_type: Patient's Rh type
        inject_incompatible: If True, force incompatible result
        match_time: Optional specific match time
    """
    compatible = is_compatible(donor_blood_type, donor_rh_type,
                                recipient_blood_type, recipient_rh_type)

    if inject_incompatible:
        # Force incompatible result
        result = "incompatible"
        # Check if already incompatible
        if compatible:
            # Need to create a scenario where it would be incompatible
            # If ABO matches but Rh doesn't, we can flip it
            if recipient_rh_type == RhType.POSITIVE and donor_rh_type == RhType.NEGATIVE:
                # This would actually be compatible by Rh rules
                # Force by setting opposite
                compatible = False
                result = "compatible" if compatible else "incompatible"
            else:
                result = "incompatible" if not compatible else "compatible"
    else:
        result = "compatible" if compatible else "incompatible"

    if match_time is None:
        # Generate random match time within last 48 hours
        hours_ago = random.randint(0, 48)
        match_time = datetime.now() - timedelta(hours=hours_ago)

    technician = random.choice(["张技师", "李技师", "王技师", "刘技师", "陈技师"])

    crossmatch = CrossMatchResult(
        match_id=generate_match_id(index),
        patient_id=patient_id,
        bag_id=bag_id,
        result=result,
        match_time=match_time,
        technician=technician,
    )
    return crossmatch.to_dict()


def generate_crossmatches_from_data(
    patients: List[dict],
    blood_units: List[dict],
    incompatibility_ratio: float = 0.15,
    output_path: Optional[str] = None,
) -> List[dict]:
    """Generate cross-match results from patient and blood unit data.

    This function pairs patients with blood units and generates cross-match
    results. For each patient, it assigns blood units that may or may not
    be compatible with their blood type.

    Args:
        patients: List of patient dictionaries
        blood_units: List of blood unit dictionaries
        incompatibility_ratio: Ratio of incompatible cross-matches to generate (0.0-1.0)
        output_path: If provided, write JSON to this path

    Returns:
        List of cross-match result dictionaries
    """
    crossmatches = []
    index = 1

    # Track assignments to avoid duplicate patient-bag pairs
    assigned_pairs = set()

    # For each patient, assign one or more blood units
    for patient in patients:
        patient_blood_type = BloodType(patient["blood_type"])
        patient_rh_type = RhType(patient["rh_type"])
        patient_id = patient["patient_id"]

        # Determine how many blood units to assign (1-3)
        num_units = random.randint(1, 3)
        available_units = [u for u in blood_units if u["bag_id"] not in assigned_pairs]

        if not available_units:
            break

        # Randomly select blood units for this patient
        selected_units = random.sample(
            available_units,
            min(num_units, len(available_units))
        )

        for unit in selected_units:
            bag_id = unit["bag_id"]
            donor_blood_type = BloodType(unit["blood_type"])
            donor_rh_type = RhType(unit["rh_type"])

            # Decide if this should be incompatible
            # Use the incompatibility ratio, but also consider actual compatibility
            actual_compatible = is_compatible(
                donor_blood_type, donor_rh_type,
                patient_blood_type, patient_rh_type
            )

            # Inject incompatibility based on ratio
            inject_incompatible = random.random() < incompatibility_ratio

            # If actual is compatible but we want incompatible,
            # we still report it as compatible (this is a simulation limitation)
            # In real scenario, incompatibility would be based on actual serology
            result_str = "incompatible" if (inject_incompatible or not actual_compatible) else "compatible"

            # Generate match time
            hours_ago = random.randint(0, 72)
            match_time = datetime.now() - timedelta(hours=hours_ago)

            technician = random.choice(["张技师", "李技师", "王技师", "刘技师", "陈技师"])

            crossmatch = CrossMatchResult(
                match_id=generate_match_id(index),
                patient_id=patient_id,
                bag_id=bag_id,
                result=result_str,
                match_time=match_time,
                technician=technician,
            )
            crossmatches.append(crossmatch.to_dict())

            assigned_pairs.add(bag_id)
            index += 1

    if output_path:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(crossmatches, f, ensure_ascii=False, indent=2)

    return crossmatches


def generate_crossmatches_simple(
    count: int = 20,
    incompatibility_ratio: float = 0.15,
    output_path: Optional[str] = None,
) -> List[dict]:
    """Generate cross-match results with random patient/bag IDs.

    This is a simpler version that generates standalone cross-match data
    without linking to actual patients or blood units.

    Args:
        count: Total number of cross-match results to generate
        incompatibility_ratio: Ratio of incompatible results
        output_path: If provided, write JSON to this path

    Returns:
        List of cross-match result dictionaries
    """
    crossmatches = []

    for i in range(count):
        patient_id = f"P{random.randint(1, 20):06d}"
        bag_id = f"BB{random.randint(1, 20):04d}"

        # Random blood types for simulation
        donor_blood_type = random.choice(list(BloodType))
        donor_rh_type = random.choice(list(RhType))
        recipient_blood_type = random.choice(list(BloodType))
        recipient_rh_type = random.choice(list(RhType))

        actual_compatible = is_compatible(
            donor_blood_type, donor_rh_type,
            recipient_blood_type, recipient_rh_type
        )

        inject_incompatible = random.random() < incompatibility_ratio
        result_str = "incompatible" if (inject_incompatible or not actual_compatible) else "compatible"

        # Generate match time
        hours_ago = random.randint(0, 72)
        match_time = datetime.now() - timedelta(hours=hours_ago)

        technician = random.choice(["张技师", "李技师", "王技师", "刘技师", "陈技师"])

        crossmatch = CrossMatchResult(
            match_id=generate_match_id(i + 1),
            patient_id=patient_id,
            bag_id=bag_id,
            result=result_str,
            match_time=match_time,
            technician=technician,
        )
        crossmatches.append(crossmatch.to_dict())

    if output_path:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(crossmatches, f, ensure_ascii=False, indent=2)

    return crossmatches


if __name__ == "__main__":
    import os
    # Generate to data/ directory relative to this file
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(script_dir)
    data_dir = os.path.join(project_dir, "data")
    os.makedirs(data_dir, exist_ok=True)

    output_file = os.path.join(data_dir, "crossmatches.json")

    # Try to load patients and blood units for linked generation
    patients_file = os.path.join(data_dir, "patients.json")
    blood_units_file = os.path.join(data_dir, "blood_units.json")

    if os.path.exists(patients_file) and os.path.exists(blood_units_file):
        with open(patients_file, 'r', encoding='utf-8') as f:
            patients = json.load(f)
        with open(blood_units_file, 'r', encoding='utf-8') as f:
            blood_units = json.load(f)
        crossmatches = generate_crossmatches_from_data(
            patients, blood_units,
            incompatibility_ratio=0.15,
            output_path=output_file
        )
        print(f"Generated {len(crossmatches)} crossmatches (linked) to {output_file}")
    else:
        # Fall back to simple generation
        crossmatches = generate_crossmatches_simple(
            count=20,
            incompatibility_ratio=0.15,
            output_path=output_file
        )
        print(f"Generated {len(crossmatches)} crossmatches (simple) to {output_file}")

    # Print summary
    compatible_count = sum(1 for c in crossmatches if c['result'] == 'compatible')
    incompatible_count = sum(1 for c in crossmatches if c['result'] == 'incompatible')
    print(f"Compatible: {compatible_count}, Incompatible: {incompatible_count}")