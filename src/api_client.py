from typing import Any, Optional

import allure
import requests

from src.models import AlertRequest, TelemetryRequest


class PumpApiClient:
    """Клиент для работы с API симулятора инфузионной помпы."""

    def __init__(self, base_url: str = "https://ips.alexgallax-edu.ru", timeout: int = 10):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()

    def _request(self, method: str, path: str, **kwargs: Any) -> requests.Response:
        url = f"{self.base_url}{path}"
        with allure.step(f"{method} {path}"):
            return self.session.request(method=method, url=url, timeout=self.timeout, **kwargs)

    # --- Раздел Pumps ---

    def get_status(self, pump_id: str) -> requests.Response:
        return self._request("GET", f"/api/v1/pumps/{pump_id}/status")

    def get_alerts(self, pump_id: str) -> requests.Response:
        return self._request("GET", f"/api/v1/pumps/{pump_id}/alerts")

    def delete_alert(self, pump_id: str, alert: AlertRequest | dict[str, Any]) -> requests.Response:
        payload = alert.model_dump(mode="json", exclude_none=True) if isinstance(alert, AlertRequest) else alert
        return self._request("DELETE", f"/api/v1/pumps/{pump_id}/alerts", json=payload)

    def delete_all_alerts(self, pump_id: str) -> requests.Response:
        return self._request("DELETE", f"/api/v1/pumps/{pump_id}/alerts/all")

    def deliver_bolus(self, pump_id: str) -> requests.Response:
        return self._request("POST", f"/api/v1/pumps/{pump_id}/bolus/deliver")

    def reset_block(self, pump_id: str) -> requests.Response:
        return self._request("POST", f"/api/v1/pumps/{pump_id}/block/reset")

    # --- Вспомогательный метод для подготовки состояния помпы ---

    def send_telemetry(self, pump_id: str, telemetry: TelemetryRequest) -> requests.Response:
        payload = telemetry.model_dump(mode="json")
        return self._request("POST", f"/api/v1/pumps/{pump_id}/telemetry", json=payload)