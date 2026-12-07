from fastapi import APIRouter, Depends, HTTPException, status

from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import Customer, Admin

from app.security.password import verify_password
from app.security.token import create_access_token

from app.security.dependencies import (
    get_current_customer,
    get_current_admin
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# ============================================================
# REQUEST SCHEMA
# ============================================================

class LoginRequest(BaseModel):

    email: str = Field(
        min_length=3,
        max_length=150
    )

    password: str = Field(
        min_length=1,
        max_length=128
    )


# ============================================================
# CUSTOMER LOGIN
# ============================================================

@router.post("/customer/login")
def customer_login(
    request: LoginRequest,
    db: Session = Depends(get_db)
):

    customer = (
        db.query(Customer)
        .filter(
            Customer.email == request.email.strip().lower()
        )
        .first()
    )

    if customer is None or not verify_password(
        request.password,
        customer.password_hash
    ):

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password."
        )

    access_token = create_access_token(
        user_id=customer.customer_id,
        role="customer"
    )

    return {

        "access_token": access_token,

        "token_type": "bearer",

        "role": "customer",

        "user": {
            "customer_id": customer.customer_id,
            "name": customer.name,
            "email": customer.email
        }

    }


# ============================================================
# ADMIN LOGIN
# ============================================================

@router.post("/admin/login")
def admin_login(
    request: LoginRequest,
    db: Session = Depends(get_db)
):

    admin = (
        db.query(Admin)
        .filter(
            Admin.email == request.email.strip().lower()
        )
        .first()
    )

    if admin is None or not verify_password(
        request.password,
        admin.password_hash
    ):

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password."
        )

    access_token = create_access_token(
        user_id=admin.admin_id,
        role="admin"
    )

    return {

        "access_token": access_token,

        "token_type": "bearer",

        "role": "admin",

        "user": {
            "admin_id": admin.admin_id,
            "name": admin.name,
            "email": admin.email
        }

    }


# ============================================================
# CURRENT CUSTOMER PROFILE
# ============================================================

@router.get("/customer/me")
def customer_profile(
    customer: Customer = Depends(get_current_customer)
):

    return {

        "customer_id": customer.customer_id,

        "name": customer.name,

        "email": customer.email,

        "role": "customer",

        "created_at": customer.created_at

    }


# ============================================================
# CURRENT ADMIN PROFILE
# ============================================================

@router.get("/admin/me")
def admin_profile(
    admin: Admin = Depends(get_current_admin)
):

    return {

        "admin_id": admin.admin_id,

        "name": admin.name,

        "email": admin.email,

        "role": "admin",

        "created_at": admin.created_at

    }