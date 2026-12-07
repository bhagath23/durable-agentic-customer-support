from fastapi import Depends, HTTPException, status

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import Customer, Admin

from app.security.token import decode_access_token


bearer_scheme = HTTPBearer(auto_error=False)


# ============================================================
# AUTHENTICATE ACCESS TOKEN
# ============================================================

def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    )
):

    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication credentials.",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if credentials is None:
        raise unauthorized

    try:

        return decode_access_token(
            credentials.credentials
        )

    except ValueError:

        raise unauthorized


# ============================================================
# AUTHENTICATED CUSTOMER
# ============================================================

def get_current_customer(
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if user["role"] != "customer":

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Customer access required."
        )

    customer = (
        db.query(Customer)
        .filter(
            Customer.customer_id == user["user_id"]
        )
        .first()
    )

    if customer is None or not customer.password_hash:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Customer account unavailable.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return customer


# ============================================================
# AUTHENTICATED ADMIN
# ============================================================

def get_current_admin(
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if user["role"] != "admin":

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required."
        )

    admin = (
        db.query(Admin)
        .filter(
            Admin.admin_id == user["user_id"]
        )
        .first()
    )

    if admin is None:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Administrator account unavailable.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return admin