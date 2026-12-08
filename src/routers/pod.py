from fastapi import APIRouter, Depends

from auth import require_admin
from dependencies import get_runpod_service
from runpod import RunPodService
from schemas import PodStatusResponse, PodActionResponse

router = APIRouter(prefix="/api/v1/pod", tags=["RunPod"], dependencies=[Depends(require_admin)])


@router.get("/status", response_model=PodStatusResponse)
async def get_pod_status(service: RunPodService = Depends(get_runpod_service)):
    return service.get_status()


@router.post("/start", response_model=PodActionResponse)
async def start_pod(service: RunPodService = Depends(get_runpod_service)):
    return service.start_pod()


@router.post("/stop", response_model=PodActionResponse)
async def stop_pod(service: RunPodService = Depends(get_runpod_service)):
    return service.stop_pod()
