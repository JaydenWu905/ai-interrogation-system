"""Run with the API working directory and Python environment."""
import argparse
import getpass
import hashlib
import secrets
from sqlmodel import Session, select
from app.database import create_db_and_tables, engine
from app.models import User


def encode(password):
    salt = secrets.token_hex(16)
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1)
    return f"scrypt:{salt}:{digest.hex()}"


def matches(password, stored):
    if not stored.startswith("scrypt:"):
        return secrets.compare_digest(password.encode(), stored.encode())
    _, salt, expected = stored.split(":")
    actual = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1)
    return secrets.compare_digest(actual.hex(), expected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for field in ("police_number", "name", "department"):
        parser.add_argument(field)
    args = parser.parse_args()
    password = getpass.getpass("Password: ")
    if not password or password != getpass.getpass("Repeat password: "):
        parser.error("Passwords must be nonempty and match")
    create_db_and_tables()
    with Session(engine) as db:
        row = db.exec(select(User).where(User.police_number == args.police_number)).first()
        if row is None:
            row = User(**vars(args))
        row.name, row.department = args.name, args.department
        row.password = encode(password)
        db.add(row)
        db.commit()
