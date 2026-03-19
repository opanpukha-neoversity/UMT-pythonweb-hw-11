from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from src.database.db import get_db
from src.database.models import User
from src.schemas import ContactCreate, ContactResponse, ContactUpdate
from src.services.auth import get_current_user
from src.services.contacts import ContactService

router = APIRouter(prefix="/api/contacts", tags=["contacts"])


@router.post("/", response_model=ContactResponse, status_code=status.HTTP_201_CREATED)
def create_contact(
    body: ContactCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = ContactService(db)
    return service.create_contact(body, current_user)


@router.get("/", response_model=list[ContactResponse])
def get_contacts(
    first_name: str | None = Query(default=None, description="Пошук за іменем"),
    last_name: str | None = Query(default=None, description="Пошук за прізвищем"),
    email: str | None = Query(default=None, description="Пошук за email"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = ContactService(db)
    return service.get_contacts(owner=current_user, first_name=first_name, last_name=last_name, email=email)


@router.get("/upcoming-birthdays", response_model=list[ContactResponse])
def get_upcoming_birthdays(
    days: int = Query(default=7, ge=1, le=30, description="Кількість днів наперед"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = ContactService(db)
    return service.get_upcoming_birthdays(owner=current_user, days=days)


@router.get("/{contact_id}", response_model=ContactResponse)
def get_contact(contact_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    service = ContactService(db)
    return service.get_contact(contact_id, current_user)


@router.put("/{contact_id}", response_model=ContactResponse)
def update_contact(
    contact_id: int,
    body: ContactUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = ContactService(db)
    return service.update_contact(contact_id, body, current_user)


@router.delete("/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contact(contact_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    service = ContactService(db)
    service.delete_contact(contact_id, current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
