from datetime import datetime, timezone
from uuid import uuid4

import pytest

from src.api_client import PumpApiClient
from src.models import TelemetryRequest


@pytest.fixture(scope="session")
def api_client() -> PumpApiClient:
    """Единый API-клиент для всех тестов."""
    return PumpApiClient()


@pytest.fixture
def pump_id() -> str:
    """Уникальный идентификатор помпы для изоляции каждого теста."""
    return f"test-pump-{uuid4().hex[:8]}"


@pytest.fixture
def send_glucose(api_client: PumpApiClient):
    """Вспомогательная фикстура для отправки показания глюкозы на помпу."""
    def _send(target_pump_id: str, glucose_value: float, unit: str = "mmol/L"):
        telemetry = TelemetryRequest(
            glucose_value=glucose_value,
            glucose_unit=unit,
            timestamp=datetime.now(timezone.utc),
        )
        response = api_client.send_telemetry(target_pump_id, telemetry)
        if response.status_code != 200:
            raise RuntimeError(
                f"Не удалось подготовить телеметрию ({glucose_value} {unit}): "
                f"статус {response.status_code}, тело: {response.text}"
            )
        return response

    return _send