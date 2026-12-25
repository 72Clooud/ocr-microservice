from unittest.mock import MagicMock
import pytest

from runpod import RunPodService
from runpod.constants import REDIS_POD_ID_KEY, DEFAULT_POD_NAME


def test_lost_pod_id_is_recovered_from_runpod():
    redis_mock = MagicMock()
    redis_mock.get.return_value = None

    client_mock = MagicMock()
    client_mock.list_pods.return_value = [
        {"id": "pod-old", "name": DEFAULT_POD_NAME, "status": "TERMINATED"},
        {"id": "pod-active", "name": DEFAULT_POD_NAME, "status": "RUNNING"},
    ]

    service = RunPodService(
        redis_client=redis_mock,
        api_key="test-key",
        client=client_mock,
    )

    # the terminated pod is skipped and the running one is remembered in Redis again
    assert service.pod_id == "pod-active"
    redis_mock.set.assert_called_once_with(REDIS_POD_ID_KEY, "pod-active")


@pytest.mark.parametrize("status", ["RUNNING", "STARTING"])
def test_start_pod_does_not_start_a_pod_twice(status):
    redis_mock = MagicMock()
    redis_mock.get.return_value = "pod-123"
    client_mock = MagicMock()
    client_mock.get_pod.return_value = {"id": "pod-123", "status": status}
    service = RunPodService(redis_client=redis_mock, api_key="test-key", client=client_mock)

    result = service.start_pod()

    assert result["status"] == status
    client_mock.start_pod.assert_not_called()
    client_mock.create_pod.assert_not_called()


def test_start_pod_when_stopped():
    redis_mock = MagicMock()
    redis_mock.get.return_value = "pod-123"

    client_mock = MagicMock()
    client_mock.get_pod.return_value = {"id": "pod-123", "status": "EXITED"}

    service = RunPodService(redis_client=redis_mock, api_key="test-key", client=client_mock)

    result = service.start_pod()
    assert result["message"] == "Pod started"
    assert result["status"] == "STARTING"
    client_mock.start_pod.assert_called_once_with("pod-123")


def test_stop_pod_when_running():
    redis_mock = MagicMock()
    redis_mock.get.return_value = "pod-123"

    client_mock = MagicMock()
    client_mock.get_pod.return_value = {"id": "pod-123", "status": "RUNNING"}

    service = RunPodService(redis_client=redis_mock, api_key="test-key", client=client_mock)

    result = service.stop_pod()
    assert result["message"] == "Pod stopped"
    assert result["status"] == "EXITED"
    client_mock.stop_pod.assert_called_once_with("pod-123")


def test_create_budget_pod_passes_llm_api_key(monkeypatch):
    from runpod import service as service_module
    monkeypatch.setattr(service_module.settings, "LLM_API_KEY", "llm-secret")

    client_mock = MagicMock()
    client_mock.get_available_gpus.return_value = [
        {"id": "NVIDIA L4", "manufacturer": "NVIDIA", "secure": True, "price": {"secure": 0.69},
         "dataCenters": [{"id": "EU-1", "availability": "HIGH"}]},
    ]
    client_mock.get_network_volume.return_value = {"dataCenter": "EU-1"}
    client_mock.create_pod.return_value = {"id": "pod-new"}

    service = RunPodService(
        redis_client=MagicMock(),
        api_key="test-key",
        template_id="tpl-1",
        network_volume_id="vol-1",
        client=client_mock,
    )
    service.create_budget_pod()

    payload = client_mock.create_pod.call_args.args[0]
    assert payload["env"] == {"LLAMA_API_KEY": "llm-secret"}
