import allure

from src.api_client import PumpApiClient
from src.models import BolusDeliverResponse, ResetBlockResponse


@allure.epic("API симулятора инфузионной помпы")
@allure.feature("Pumps: подача болюса и сброс блокировки")
class TestPumpActions:

    @allure.story("Подача болюса")
    @allure.title("POST /bolus/deliver при нормальной глюкозе возвращает валидный ответ")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_deliver_bolus_normal_glucose(self, api_client: PumpApiClient, pump_id: str, send_glucose):
        send_glucose(pump_id, 5.5)

        response = api_client.deliver_bolus(pump_id)
        assert response.status_code == 200, (
            f"Ожидался статус 200 при подаче болюса, получено {response.status_code}: {response.text}"
        )
        result = BolusDeliverResponse.model_validate(response.json())
        assert result.status, "Поле status в ответе bolus/deliver не должно быть пустым"
        assert result.message, "Поле message в ответе bolus/deliver не должно быть пустым"

    @allure.story("Подача болюса")
    @allure.title("POST /bolus/deliver при критически низкой глюкозе не разрешает обычную подачу")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_deliver_bolus_low_glucose(self, api_client: PumpApiClient, pump_id: str, send_glucose):
        send_glucose(pump_id, 2.5)

        response = api_client.deliver_bolus(pump_id)
        assert response.status_code == 200, (
            f"Ожидался статус 200, получено {response.status_code}: {response.text}"
        )
        result = BolusDeliverResponse.model_validate(response.json())
        assert result.status != "allowed", (
            f"При критически низкой глюкозе (2.5) болюс не должен иметь статус 'allowed', получено: {result}"
        )

    @allure.story("Сброс блокировки")
    @allure.title("POST /block/reset возвращает валидный ответ ResetBlockResponse")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_reset_block(self, api_client: PumpApiClient, pump_id: str, send_glucose):
        send_glucose(pump_id, 18.0)

        response = api_client.reset_block(pump_id)
        assert response.status_code == 200, (
            f"Ожидался статус 200 при сбросе блокировки, получено {response.status_code}: {response.text}"
        )
        result = ResetBlockResponse.model_validate(response.json())
        assert result.status, "Поле status в ответе block/reset не должно быть пустым"
        assert result.message, "Поле message в ответе block/reset не должно быть пустым"

    @allure.story("Негативные сценарии")
    @allure.title("POST /bolus/deliver и /block/reset с пустым pump_id возвращают 404")
    @allure.severity(allure.severity_level.NORMAL)
    def test_actions_empty_pump_id_return_404(self, api_client: PumpApiClient):
        bolus_resp = api_client.deliver_bolus("")
        reset_resp = api_client.reset_block("")

        assert bolus_resp.status_code == 404, (
            f"Для /bolus/deliver с пустым pump_id ожидался 404, получено {bolus_resp.status_code}"
        )
        assert reset_resp.status_code == 404, (
            f"Для /block/reset с пустым pump_id ожидался 404, получено {reset_resp.status_code}"
        )