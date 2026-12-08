import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import settings
from routers import invoices, pod, reports
from runpod import RunPodError

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()],
)

logger = logging.getLogger(__name__)

app = FastAPI(title=settings.PROJECT_NAME)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.exception_handler(RunPodError)
async def runpod_error_handler(request: Request, exc: RunPodError) -> JSONResponse:
    logger.error(f"[RunPod] {exc}")
    return JSONResponse(status_code=502, content={"detail": str(exc)})


app.include_router(invoices.router)
app.include_router(pod.router)
app.include_router(reports.router)
