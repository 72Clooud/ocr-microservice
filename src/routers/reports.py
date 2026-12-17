import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import Engine

from auth import EMPLOYEE_ROLE, CurrentUser, get_current_user
from dependencies import get_db_engine, get_s3_client, get_s3_presign_client
from reports import generate_invoices_report
from schemas import InvoiceReportRequest, InvoiceReportResponse

router = APIRouter(prefix="/api/v1/reports", tags=["Reports"], dependencies=[Depends(get_current_user)])
logger = logging.getLogger(__name__)


@router.post("/invoices", response_model=InvoiceReportResponse)
def create_invoices_report(
    filters: InvoiceReportRequest,
    engine: Engine = Depends(get_db_engine),
    s3_client=Depends(get_s3_client),
    presign_client=Depends(get_s3_presign_client),
    user: CurrentUser = Depends(get_current_user),
) -> InvoiceReportResponse:
    # an employee may only report on own invoices, regardless of the filters sent by the client
    uploaded_by = user.user_id if user.role == EMPLOYEE_ROLE else filters.uploaded_by
    try:
        result = generate_invoices_report(
            engine=engine,
            s3_client=s3_client,
            presign_client=presign_client,
            issue_date_from=filters.issue_date_from,
            issue_date_to=filters.issue_date_to,
            created_at_from=filters.created_at_from,
            created_at_to=filters.created_at_to,
            status_id=filters.status_id,
            uploaded_by=uploaded_by,
            supplier_id=filters.supplier_id,
            currency=filters.currency,
            limit=filters.limit or 50000,
        )
        return InvoiceReportResponse(**result)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        logger.error(f"[Reports] Error generating report: {exc}")
        raise HTTPException(status_code=500, detail=f"Failed to generate report: {exc}")
