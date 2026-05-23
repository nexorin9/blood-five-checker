"""Blood unit data generator for testing."""
import json
import random
from datetime import date, timedelta
from typing import Optional

from blood_checker.models import BloodBag, BloodType, RhType, StorageCondition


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

MANUFACTURERS = [
    "中国红十字会血液中心",
    "北京血液中心",
    "上海血液中心",
    "广州血液中心",
    "深圳血液中心",
]

STORAGE_CONDITIONS = [
    StorageCondition.REFRIGERATED,
    StorageCondition.FROZEN,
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


def generate_collection_date(seed_date: Optional[date] = None, max_days_ago: int = 30) -> date:
    """Generate random collection date within last max_days_ago days."""
    if seed_date is None:
        seed_date = date.today()
    days_ago = random.randint(0, max_days_ago)
    return seed_date - timedelta(days=days_ago)


def generate_expiration_date(collection_date: date, min_days: int = 25, max_days: int = 35) -> date:
    """Generate expiration date based on collection date."""
    valid_days = random.randint(min_days, max_days)
    return collection_date + timedelta(days=valid_days)


def generate_blood_bag(
    bag_id: str,
    include_abnormal: bool = False,
    abnormal_type: Optional[str] = None,
    seed_date: Optional[date] = None,
) -> dict:
    """Generate a single blood bag data.

    Args:
        bag_id: Unique bag identifier
        include_abnormal: Whether to inject abnormality
        abnormal_type: Type of abnormality ('expired', 'expiring', 'wrong_blood_type', 'low_volume')
        seed_date: Reference date for generation
    """
    if seed_date is None:
        seed_date = date.today()

    blood_type = choose_blood_type()
    rh_type = choose_rh_type()

    if include_abnormal and abnormal_type:
        if abnormal_type == 'expired':
            collection_date = seed_date - timedelta(days=40)
            expiration_date = collection_date + timedelta(days=25)
        elif abnormal_type == 'expiring':
            collection_date = seed_date - timedelta(days=32)
            expiration_date = collection_date + timedelta(days=33)
        elif abnormal_type == 'wrong_blood_type':
            collection_date = generate_collection_date(seed_date, max_days_ago=30)
            expiration_date = generate_expiration_date(collection_date)
        elif abnormal_type == 'low_volume':
            collection_date = generate_collection_date(seed_date, max_days_ago=30)
            expiration_date = generate_expiration_date(collection_date)
            volume_ml = random.uniform(150, 180)
        else:
            collection_date = generate_collection_date(seed_date, max_days_ago=30)
            expiration_date = generate_expiration_date(collection_date)
            volume_ml = random.uniform(200, 400)
    else:
        collection_date = generate_collection_date(seed_date, max_days_ago=30)
        expiration_date = generate_expiration_date(collection_date)
        volume_ml = random.uniform(200, 400)

    if not (include_abnormal and abnormal_type in ('low_volume',)):
        volume_ml = random.uniform(200, 400)

    storage = random.choice(STORAGE_CONDITIONS)
    manufacturer = random.choice(MANUFACTURERS)

    bag = BloodBag(
        bag_id=bag_id,
        blood_type=blood_type,
        rh_type=rh_type,
        volume_ml=round(volume_ml, 1),
        collection_date=collection_date,
        expiration_date=expiration_date,
        storage=storage,
        manufacturer=manufacturer,
    )
    return bag.to_dict()


def generate_blood_units(
    count: int = 20,
    abnormal_ratio: float = 0.2,
    seed_date: Optional[date] = None,
    output_path: Optional[str] = None,
) -> list:
    """Generate multiple blood units with some abnormal ones.

    Args:
        count: Total number of blood units to generate
        abnormal_ratio: Ratio of abnormal blood units (0.0-1.0)
        seed_date: Reference date for generation
        output_path: If provided, write JSON to this path

    Returns:
        List of blood unit dictionaries
    """
    if seed_date is None:
        seed_date = date.today()

    abnormal_types = ['expired', 'expiring', 'low_volume']
    abnormal_count = int(count * abnormal_ratio)
    normal_count = count - abnormal_count

    blood_units = []

    # Generate normal blood units
    for i in range(normal_count):
        bag_id = f"BB{str(i+1).zfill(4)}"
        unit = generate_blood_bag(bag_id, include_abnormal=False, seed_date=seed_date)
        blood_units.append(unit)

    # Generate abnormal blood units
    for i in range(abnormal_count):
        bag_id = f"BB{str(normal_count + i + 1).zfill(4)}"
        abnormal_type = random.choice(abnormal_types)
        unit = generate_blood_bag(bag_id, include_abnormal=True, abnormal_type=abnormal_type, seed_date=seed_date)
        blood_units.append(unit)

    # Shuffle to mix normal and abnormal
    random.shuffle(blood_units)

    if output_path:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(blood_units, f, ensure_ascii=False, indent=2)

    return blood_units


if __name__ == "__main__":
    import os
    # Generate to data/ directory relative to this file
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(script_dir)
    data_dir = os.path.join(project_dir, "data")
    os.makedirs(data_dir, exist_ok=True)

    output_file = os.path.join(data_dir, "blood_units.json")
    units = generate_blood_units(count=20, abnormal_ratio=0.2, output_file=output_file)
    print(f"Generated {len(units)} blood units to {output_file}")

    # Print summary
    expired_count = sum(1 for u in units if date.fromisoformat(u['expiration_date']) < date.today())
    expiring_count = sum(1 for u in units if 0 < (date.fromisoformat(u['expiration_date']) - date.today()).days <= 3)
    print(f"Expired: {expired_count}, Expiring soon (3 days): {expiring_count}")