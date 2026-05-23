"""Blood checker data models."""
from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum
from typing import Optional


class BloodType(Enum):
    """ABO blood type enum."""
    A = "A"
    B = "B"
    AB = "AB"
    O = "O"


class RhType(Enum):
    """Rh blood type enum."""
    POSITIVE = "+"
    NEGATIVE = "-"


class StorageCondition(Enum):
    """Blood storage condition enum."""
    REFRIGERATED = "refrigerated"
    FROZEN = "frozen"
    ROOM_TEMP = "room_temp"


@dataclass
class Patient:
    """Patient data model.

    Attributes:
        patient_id: 患者ID
        name: 姓名
        hospital_id: 住院号
        blood_type: ABO血型
        rh_type: Rh血型（阴阳性）
        department: 科室
        bed_number: 床号
        diagnosis: 诊断
        transfusion_order: 输血医嘱（血量要求）
    """
    patient_id: str
    name: str
    hospital_id: str
    blood_type: BloodType
    rh_type: RhType
    department: str = ""
    bed_number: str = ""
    diagnosis: str = ""
    transfusion_order: float = 0.0

    def __post_init__(self):
        """Validate patient data."""
        if not self.patient_id:
            raise ValueError("患者ID不能为空")
        if self.transfusion_order < 0:
            raise ValueError("输血医嘱血量不能为负")

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "patient_id": self.patient_id,
            "name": self.name,
            "hospital_id": self.hospital_id,
            "blood_type": self.blood_type.value,
            "rh_type": self.rh_type.value,
            "department": self.department,
            "bed_number": self.bed_number,
            "diagnosis": self.diagnosis,
            "transfusion_order": self.transfusion_order,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Patient":
        """Create from dictionary."""
        return cls(
            patient_id=data["patient_id"],
            name=data["name"],
            hospital_id=data["hospital_id"],
            blood_type=BloodType(data["blood_type"]),
            rh_type=RhType(data["rh_type"]),
            department=data.get("department", ""),
            bed_number=data.get("bed_number", ""),
            diagnosis=data.get("diagnosis", ""),
            transfusion_order=data.get("transfusion_order", 0.0),
        )


@dataclass
class CrossMatchResult:
    """Cross-match result data model.

    Attributes:
        match_id: 配血编号
        patient_id: 患者ID
        bag_id: 血袋编号
        result: 配血结果（相容/不相容）
        match_time: 配血时间
        technician: 配血员
    """
    match_id: str
    patient_id: str
    bag_id: str
    result: str  # "compatible" or "incompatible"
    match_time: datetime = field(default_factory=datetime.now)
    technician: str = ""

    def __post_init__(self):
        """Validate cross-match data."""
        if not self.match_id:
            raise ValueError("配血编号不能为空")
        if self.result not in ("compatible", "incompatible"):
            raise ValueError("配血结果必须为 'compatible' 或 'incompatible'")

    def is_compatible(self) -> bool:
        """Check if cross-match is compatible."""
        return self.result == "compatible"

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "match_id": self.match_id,
            "patient_id": self.patient_id,
            "bag_id": self.bag_id,
            "result": self.result,
            "match_time": self.match_time.isoformat() if isinstance(self.match_time, datetime) else self.match_time,
            "technician": self.technician,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "CrossMatchResult":
        """Create from dictionary."""
        match_time = data["match_time"]
        if isinstance(match_time, str):
            match_time = datetime.fromisoformat(match_time)
        return cls(
            match_id=data["match_id"],
            patient_id=data["patient_id"],
            bag_id=data["bag_id"],
            result=data["result"],
            match_time=match_time,
            technician=data.get("technician", ""),
        )


@dataclass
class BloodBag:
    """Blood bag data model.

    Attributes:
        bag_id: 血袋编号（条形码/RFID）
        blood_type: ABO血型
        rh_type: Rh血型（阴阳性）
        volume_ml: 血量（毫升）
        collection_date: 采血日期
        expiration_date: 有效期
        storage: 存储条件
        manufacturer: 生产厂家
    """
    bag_id: str
    blood_type: BloodType
    rh_type: RhType
    volume_ml: float
    collection_date: date
    expiration_date: date
    storage: StorageCondition = StorageCondition.REFRIGERATED
    manufacturer: str = ""

    def __post_init__(self):
        """Validate blood bag data."""
        if not self.bag_id:
            raise ValueError("血袋编号不能为空")
        if self.volume_ml <= 0:
            raise ValueError("血量必须大于0")
        if self.collection_date >= self.expiration_date:
            raise ValueError("采血日期必须早于有效期")

    def is_expired(self, check_date: Optional[date] = None) -> bool:
        """Check if blood bag is expired."""
        if check_date is None:
            check_date = date.today()
        return check_date > self.expiration_date

    def days_until_expiration(self, check_date: Optional[date] = None) -> int:
        """Calculate days until expiration."""
        if check_date is None:
            check_date = date.today()
        return (self.expiration_date - check_date).days

    def is_near_expiration(self, days: int = 3, check_date: Optional[date] = None) -> bool:
        """Check if blood bag is near expiration (within specified days)."""
        if check_date is None:
            check_date = date.today()
        remaining = (self.expiration_date - check_date).days
        return 0 < remaining <= days

    def volume_valid(self, required_ml: float, tolerance: float = 0.1) -> bool:
        """Check if volume meets requirement with tolerance.

        Args:
            required_ml: Required volume in ml
            tolerance: Fraction of required volume that can be short (0.0-1.0)
                      e.g., tolerance=0.1 means can be up to 10% short of required

        Returns:
            True if volume >= required * (1 - tolerance)
        """
        min_required = required_ml * (1 - tolerance)
        return self.volume_ml >= min_required

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "bag_id": self.bag_id,
            "blood_type": self.blood_type.value,
            "rh_type": self.rh_type.value,
            "volume_ml": self.volume_ml,
            "collection_date": self.collection_date.isoformat(),
            "expiration_date": self.expiration_date.isoformat(),
            "storage": self.storage.value,
            "manufacturer": self.manufacturer,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "BloodBag":
        """Create from dictionary."""
        return cls(
            bag_id=data["bag_id"],
            blood_type=BloodType(data["blood_type"]),
            rh_type=RhType(data["rh_type"]),
            volume_ml=data["volume_ml"],
            collection_date=date.fromisoformat(data["collection_date"]),
            expiration_date=date.fromisoformat(data["expiration_date"]),
            storage=StorageCondition(data.get("storage", "refrigerated")),
            manufacturer=data.get("manufacturer", ""),
        )