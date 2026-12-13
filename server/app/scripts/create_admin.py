import argparse

from app.database import SessionLocal
from app.models.user import User
from app.utils.security import hash_password


def main() -> None:
    parser = argparse.ArgumentParser(description="Create or promote a CivicFix admin account")
    parser.add_argument("--email", required=True)
    parser.add_argument("--full-name", required=True)
    parser.add_argument("--password", required=True)
    args = parser.parse_args()

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == args.email).first()
        if user is None:
            user = User(full_name=args.full_name, email=args.email, hashed_password=hash_password(args.password), role="admin")
            db.add(user)
        else:
            user.role = "admin"
            user.full_name = args.full_name
            user.hashed_password = hash_password(args.password)
            user.is_active = True
        db.commit()
        print(f"Admin account ready: {user.email}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
