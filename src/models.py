from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, TypeAdapter


class AlertLevel(str, Enum):
    OFF = "off"
    NOTIFICATION = "notification"
    WARNING = "warning"
    CRITICAL = "critical"


class BolusStatus(str, Enum):
    PUMP_OFF = "pump_off"
    LIMIT_CHECK = "limit_check"
    ALLOWED = "allowed"
    WITH_WARNING = "with_warning"
    SUSPENDED = "suspended"
    BLOCKED = "blocked"


class GlucoseLevel(str, Enum):
    NORMAL = "normal"
    LOW = "low"
    HIGH = "high"


class PumpStateResponse(BaseModel):
    is_on: Optional[bool] = None
    current_glucose_value: Optional[float] = None
    glucose_level: Optional[GlucoseLevel] = None
    alert_level: Optional[AlertLevel] = None
    bolus_status: Optional[BolusStatus] = None
    basal_speed_pc: Optional[int] = None
    manual_action_required: Optional[bool] = None
    message: Optional[str] = None
    action_message: Optional[str] = None
    alerts_count: int = 0


class AlertRequest(BaseModel):
    level: Optional[AlertLevel] = None
    level_str: str = ""
    message: str = ""
    action_message: str = ""
    timestamp: Optional[datetime] = None


class AlertResponse(BaseModel):
    level: Optional[AlertLevel] = None
    level_str: str = ""
    message: str = ""
    action_message: str = ""
    timestamp: Optional[datetime] = None


AlertListAdapter = TypeAdapter(list[AlertResponse])


class BolusDeliverResponse(BaseModel):
    status: str
    message: str


class ResetBlockResponse(BaseModel):
    status: str
    message: str


class TelemetryRequest(BaseModel):
    glucose_value: float
    glucose_unit: str = "mmol/L"
    timestamp: datetime