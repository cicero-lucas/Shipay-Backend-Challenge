import secrets
from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.engine import Connection
from ..db.session import get_db
from ..db.tables import users, roles
from ..schemas.schemas import UserCreate, UserResponse

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/", response_model=UserResponse, status_code=201)
def create_user(payload: UserCreate, db: Connection = Depends(get_db)):
    role = db.execute(roles.select().where(roles.c.id == payload.role_id)).fetchone()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    password = payload.password or secrets.token_urlsafe(12)

    result = db.execute(
        users.insert().values(
            name=payload.name,
            email=payload.email,
            password=password,
            role_id=payload.role_id,
            created_at=date.today(),
        ).returning(users.c.id, users.c.name, users.c.email, users.c.role_id)
    )
    db.commit()
    return result.fetchone()._mapping
