import allure
import pytest

from src.api_client import PumpApiClient
from src.models import AlertRequest, AlertResponse


@allure.epic("API симулятора инфузионной помпы")
@allure.feature("Pumps: управление алертами")
class TestPumpAlerts:

    @allure.story("Получение списка алертов")
    @allure.title("GET /alerts возвращает пустой список для новой помпы")
    @allure.severity(allure.severity_level.NORMAL)
    def test_get_alerts_empty_for_new_pump(self, api_client: PumpApiClient, pump_id: str):
        response = api_client.get_alerts(pump_id)

        assert response.status_code == 200, f"Ожидался статус 200, получено {response.status_code}"
        alerts = [AlertResponse.model_validate(item) for item in response.json()]
        assert alerts == [], f"Для новой помпы ожидался пустой список алертов, получено {alerts}"

    @allure.story("Получение списка алертов")
    @allure.title("GET /alerts возвращает алерт после критического уровня глюкозы")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize(
        "critical_glucose",
        [
            pytest.param(2.5, id="critical_low_glucose"),
            pytest.param(18.0, id="critical_high_glucose"),
        ],
    )
    def test_get_alerts_after_critical_glucose(
        self, api_client: PumpApiClient, pump_id: str, send_glucose, critical_glucose: float
    ):
        send_glucose(pump_id, critical_glucose)

        response = api_client.get_alerts(pump_id)
        assert response.status_code == 200, f"Ожидался статус 200, получено {response.status_code}"

        alerts = [AlertResponse.model_validate(item) for item in response.json()]
        assert len(alerts) >= 1, (
            f"После критической глюкозы {critical_glucose} ожидался минимум 1 алерт, получено 0"
        )

    @allure.story("Удаление одного алерта")
    @allure.title("DELETE /alerts удаляет указанный алерт из списка")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_delete_single_alert(self, api_client: PumpApiClient, pump_id: str, send_glucose):
        send_glucose(pump_id, 2.5)
        alerts_before = [AlertResponse.model_validate(item) for item in api_client.get_alerts(pump_id).json()]
        assert len(alerts_before) >= 1, "Не удалось создать алерт для теста удаления"

        target_alert = AlertRequest(**alerts_before[0].model_dump())
        response = api_client.delete_alert(pump_id, target_alert)

        assert response.status_code == 200, (
            f"Ожидался статус 200 при удалении алерта, получено {response.status_code}: {response.text}"
        )
        alerts_after = [AlertResponse.model_validate(item) for item in response.json()]
        assert len(alerts_after) == len(alerts_before) - 1, (
            f"Ожидалось {len(alerts_before) - 1} алертов после удаления, получено {len(alerts_after)}"
        )

    @allure.story("Удаление всех алертов")
    @allure.title("DELETE /alerts/all очищает все алерты помпы")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_delete_all_alerts(self, api_client: PumpApiClient, pump_id: str, send_glucose):
        send_glucose(pump_id, 2.5)
        send_glucose(pump_id, 18.0)

        response = api_client.delete_all_alerts(pump_id)
        assert response.status_code == 200, f"Ожидался статус 200, получено {response.status_code}"

        remaining = [AlertResponse.model_validate(item) for item in response.json()]
        assert remaining == [], f"После DELETE /alerts/all ожидался пустой список, получено {remaining}"

    @allure.story("Негативные сценарии")
    @allure.title("DELETE /alerts с невалидным level возвращает 422")
    @allure.severity(allure.severity_level.NORMAL)
    def test_delete_alert_invalid_level_returns_422(self, api_client: PumpApiClient, pump_id: str):
        response = api_client.delete_alert(pump_id, {"level": "invalid_level_value"})

        assert response.status_code == 422, (
            f"Для невалидного поля level ожидался статус 422, получено {response.status_code}: {response.text}"
        )