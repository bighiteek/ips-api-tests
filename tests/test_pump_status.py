import allure
import pytest

from src.api_client import PumpApiClient
from src.models import GlucoseLevel, PumpStateResponse


@allure.epic("API симулятора инфузионной помпы")
@allure.feature("Pumps: статус помпы")
class TestPumpStatus:

    @allure.story("Получение статуса новой помпы")
    @allure.title("GET /status возвращает валидную модель PumpStateResponse")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_get_status_new_pump(self, api_client: PumpApiClient, pump_id: str):
        response = api_client.get_status(pump_id)

        assert response.status_code == 200, (
            f"Ожидался статус 200 для новой помпы {pump_id}, получено {response.status_code}: {response.text}"
        )
        state = PumpStateResponse.model_validate(response.json())
        assert state.alerts_count == 0, f"У новой помпы ожидалось 0 алертов, получено {state.alerts_count}"

    @allure.story("Обновление статуса после телеметрии")
    @allure.title("GET /status корректно отражает уровень глюкозы")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize(
        "glucose_value, expected_level",
        [
            pytest.param(3.0, GlucoseLevel.LOW, id="low_glucose"),
            pytest.param(5.5, GlucoseLevel.NORMAL, id="normal_glucose"),
            pytest.param(15.0, GlucoseLevel.HIGH, id="high_glucose"),
        ],
    )
    def test_get_status_reflects_glucose_level(
        self,
        api_client: PumpApiClient,
        pump_id: str,
        send_glucose,
        glucose_value: float,
        expected_level: GlucoseLevel,
    ):
        send_glucose(pump_id, glucose_value)

        response = api_client.get_status(pump_id)
        assert response.status_code == 200, f"Ожидался статус 200, получено {response.status_code}"

        state = PumpStateResponse.model_validate(response.json())
        assert state.current_glucose_value == pytest.approx(glucose_value), (
            f"Ожидалось значение глюкозы {glucose_value}, получено {state.current_glucose_value}"
        )
        assert state.glucose_level == expected_level, (
            f"Для глюкозы {glucose_value} ожидался уровень {expected_level}, получено {state.glucose_level}"
        )

    @allure.story("Негативные сценарии")
    @allure.title("GET /status с пустым pump_id возвращает 404")
    @allure.severity(allure.severity_level.NORMAL)
    def test_get_status_empty_pump_id_returns_404(self, api_client: PumpApiClient):
        response = api_client.get_status("")

        assert response.status_code == 404, (
            f"Для пустого pump_id ожидался статус 404, получено {response.status_code}"
        )