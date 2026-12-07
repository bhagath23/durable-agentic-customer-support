from getpass import getpass

from app.database.connection import SessionLocal
from app.database.models import Customer, Admin
from app.security.password import hash_password


def seed_auth():

    customer_password = getpass("Set demo customer password: ")
    admin_password = getpass("Set admin password: ")

    if min(len(customer_password), len(admin_password)) < 12:
        raise ValueError("Passwords must contain at least 12 characters.")

    if customer_password == admin_password:
        raise ValueError("Customer and admin passwords must be different.")

    db = SessionLocal()

    try:

        # ==================================================
        # ASSIGN CUSTOMER PASSWORDS
        # ==================================================

        customers = db.query(Customer).all()

        updated_count = 0

        for customer in customers:

            if not customer.password_hash:

                customer.password_hash = hash_password(
                    customer_password
                )

                updated_count += 1

                print(
                    f"Customer configured: {customer.email}"
                )

        # ==================================================
        # CREATE ADMIN ACCOUNT
        # ==================================================

        admin_email = "admin@support.com"

        admin = (
            db.query(Admin)
            .filter(Admin.email == admin_email)
            .first()
        )

        if admin is None:

            admin = Admin(
                name="Support Administrator",
                email=admin_email,
                password_hash=hash_password(admin_password)
            )

            db.add(admin)

            print(f"Admin created: {admin_email}")

        else:

            print("Admin account already exists.")

        db.commit()

        print("\nAuthentication setup completed.")
        print(f"Customers updated: {updated_count}")

    except Exception:

        db.rollback()
        raise

    finally:

        db.close()


if __name__ == "__main__":

    seed_auth()