from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import Admin
from app.security.dependencies import get_current_admin
from app.services.recovery_service import recover_pending_refunds


router = APIRouter(
    prefix="/recovery",
    tags=["Recovery"]
)


@router.post("/run")
def run_recovery(
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):

    return recover_pending_refunds(db)