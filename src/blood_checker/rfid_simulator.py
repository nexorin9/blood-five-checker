"""RFID scan event simulator for blood bag verification."""
import json
import random
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional, List


@dataclass
class RfidScanEvent:
    """RFID scan event data model.

    Attributes:
        event_id: 事件编号
        bag_id: 血袋编号
        scan_time: 扫描时间
        device_id: 扫描设备ID
        location: 扫描位置（如护士站、输血科、病区）
        operator: 操作人员ID
        scan_mode: 扫描模式（batch/single）
    """
    event_id: str
    bag_id: str
    scan_time: datetime
    device_id: str
    location: str
    operator: str = ""
    scan_mode: str = "single"  # "batch" or "single"

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "event_id": self.event_id,
            "bag_id": self.bag_id,
            "scan_time": self.scan_time.isoformat() if isinstance(self.scan_time, datetime) else self.scan_time,
            "device_id": self.device_id,
            "location": self.location,
            "operator": self.operator,
            "scan_mode": self.scan_mode,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "RfidScanEvent":
        """Create from dictionary."""
        scan_time = data["scan_time"]
        if isinstance(scan_time, str):
            scan_time = datetime.fromisoformat(scan_time)
        return cls(
            event_id=data["event_id"],
            bag_id=data["bag_id"],
            scan_time=scan_time,
            device_id=data["device_id"],
            location=data["location"],
            operator=data.get("operator", ""),
            scan_mode=data.get("scan_mode", "single"),
        )


# 设备ID前缀（模拟不同科室的扫码枪）
DEVICE_PREFIXES = [
    "RD-NURSE-",   # 护士站
    "RD-BLOOD-",   # 输血科
    "RD-WARD-",    # 病区
    "RD-OR-",      # 手术室
]

# 扫描位置
LOCATIONS = [
    "三楼护士站-A区",
    "三楼护士站-B区",
    "输血科值班室",
    "内科楼五层护士站",
    "外科楼手术室",
    "急诊科输血区",
    "儿科病区",
    "妇产科病区",
]

# 操作人员ID（模拟护士工号）
OPERATORS = [
    "N001", "N002", "N003", "N004", "N005",
    "N006", "N007", "N008", "N009", "N010",
]


def generate_device_id(location_hint: Optional[str] = None) -> str:
    """Generate a device ID based on location hint.

    Args:
        location_hint: Optional location string to bias device selection

    Returns:
        Device ID string
    """
    if location_hint:
        if "护士站" in location_hint:
            prefix = "RD-NURSE-"
        elif "输血科" in location_hint:
            prefix = "RD-BLOOD-"
        elif "手术室" in location_hint:
            prefix = "RD-OR-"
        elif "病区" in location_hint:
            prefix = "RD-WARD-"
        else:
            prefix = random.choice(DEVICE_PREFIXES)
    else:
        prefix = random.choice(DEVICE_PREFIXES)

    # 设备序号
    suffix = random.randint(1, 20)
    return f"{prefix}{str(suffix).zfill(3)}"


def generate_single_scan_event(
    bag_id: str,
    scan_time: Optional[datetime] = None,
    location: Optional[str] = None,
    device_id: Optional[str] = None,
    operator: Optional[str] = None,
    event_id: Optional[str] = None,
) -> RfidScanEvent:
    """Generate a single RFID scan event.

    Args:
        bag_id: Blood bag ID to scan
        scan_time: Specific scan time (default: now)
        location: Scan location
        device_id: Device ID
        operator: Operator ID
        event_id: Event ID (auto-generated if not provided)

    Returns:
        RfidScanEvent instance
    """
    if scan_time is None:
        scan_time = datetime.now()
    if location is None:
        location = random.choice(LOCATIONS)
    if device_id is None:
        device_id = generate_device_id(location)
    if operator is None:
        operator = random.choice(OPERATORS)
    if event_id is None:
        event_id = f"EVT{scan_time.strftime('%Y%m%d%H%M%S')}{random.randint(100, 999)}"

    return RfidScanEvent(
        event_id=event_id,
        bag_id=bag_id,
        scan_time=scan_time,
        device_id=device_id,
        location=location,
        operator=operator,
        scan_mode="single",
    )


def generate_batch_scan_events(
    bag_ids: List[str],
    base_time: Optional[datetime] = None,
    location: Optional[str] = None,
    interval_seconds: int = 3,
) -> List[RfidScanEvent]:
    """Generate batch scan events for multiple blood bags.

    Simulates a nurse scanning a row of blood bags in quick succession.

    Args:
        bag_ids: List of blood bag IDs to scan
        base_time: Starting time for batch scan
        location: Scan location (same for all events)
        interval_seconds: Time interval between consecutive scans

    Returns:
        List of RfidScanEvent instances
    """
    if base_time is None:
        base_time = datetime.now()
    if location is None:
        location = random.choice(LOCATIONS)

    device_id = generate_device_id(location)
    operator = random.choice(OPERATORS)

    events = []
    for i, bag_id in enumerate(bag_ids):
        scan_time = base_time + timedelta(seconds=i * interval_seconds)
        event_id = f"EVT{scan_time.strftime('%Y%m%d%H%M%S')}{random.randint(100, 999)}"

        event = RfidScanEvent(
            event_id=event_id,
            bag_id=bag_id,
            scan_time=scan_time,
            device_id=device_id,
            location=location,
            operator=operator,
            scan_mode="batch",
        )
        events.append(event)

    return events


def generate_scan_events_from_bags(
    blood_bags: List[dict],
    batch_size: int = 5,
    batch_interval_minutes: int = 30,
    seed_time: Optional[datetime] = None,
) -> List[RfidScanEvent]:
    """Generate scan events from blood bag list.

    Simulates real-world scanning patterns where bags are scanned
    in batches at different times (e.g., when received from blood bank,
    before transfusion, etc.).

    Args:
        blood_bags: List of blood bag dictionaries
        batch_size: Number of bags per batch scan
        batch_interval_minutes: Interval between batches in minutes
        seed_time: Starting time for first batch

    Returns:
        List of RfidScanEvent instances
    """
    if seed_time is None:
        seed_time = datetime.now()

    events = []
    bag_ids = [bag.get("bag_id") or bag.get("bag_code", "") for bag in blood_bags]

    # Filter out empty bag IDs
    bag_ids = [bid for bid in bag_ids if bid]

    if not bag_ids:
        return events

    # Generate batches
    current_time = seed_time
    idx = 0

    while idx < len(bag_ids):
        # Determine batch size for this round
        current_batch_size = min(batch_size, len(bag_ids) - idx)
        batch_bags = bag_ids[idx:idx + current_batch_size]

        # Generate batch events
        batch_events = generate_batch_scan_events(
            bag_ids=batch_bags,
            base_time=current_time,
            location=None,  # Random location per batch
            interval_seconds=random.randint(2, 5),
        )
        events.extend(batch_events)

        # Move to next batch time
        idx += current_batch_size
        current_time += timedelta(minutes=batch_interval_minutes)

    return events


def generate_rfid_events_json(
    blood_bags: List[dict],
    output_path: str,
    batch_size: int = 5,
    batch_interval_minutes: int = 30,
    seed_time: Optional[datetime] = None,
) -> List[dict]:
    """Generate RFID events and write to JSON file.

    Args:
        blood_bags: List of blood bag dictionaries
        output_path: Output JSON file path
        batch_size: Number of bags per batch scan
        batch_interval_minutes: Interval between batches in minutes
        seed_time: Starting time for first batch

    Returns:
        List of event dictionaries
    """
    events = generate_scan_events_from_bags(
        blood_bags=blood_bags,
        batch_size=batch_size,
        batch_interval_minutes=batch_interval_minutes,
        seed_time=seed_time,
    )

    event_dicts = [event.to_dict() for event in events]

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(event_dicts, f, ensure_ascii=False, indent=2)

    return event_dicts


if __name__ == "__main__":
    import os
    from blood_unit_generator import generate_blood_units

    # Generate sample blood bags
    blood_bags = generate_blood_units(count=20, abnormal_ratio=0.2)

    # Output path
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(script_dir)
    data_dir = os.path.join(project_dir, "data")
    os.makedirs(data_dir, exist_ok=True)
    output_file = os.path.join(data_dir, "rfid_events.json")

    # Generate events
    events = generate_rfid_events_json(blood_bags, output_file, batch_size=5)
    print(f"Generated {len(events)} RFID scan events to {output_file}")

    # Print summary
    batch_count = sum(1 for e in events if e["scan_mode"] == "batch")
    single_count = sum(1 for e in events if e["scan_mode"] == "single")
    print(f"Batch scans: {batch_count}, Single scans: {single_count}")