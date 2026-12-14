from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from app.database import get_session
from app.models import (
    Adopter,
    AdopterCreate,
    AdopterRead,
    AdopterReadWithAnimals,
    AdopterUpdate,
)

router = APIRouter(prefix="/adopters", tags=["Adoptants"])


def get_adopter_or_404(adopter_id: int, session: Session) -> Adopter:
    adopter = session.get(Adopter, adopter_id)
    if not adopter:
        raise HTTPException(status_code=404, detail="Adoptant introuvable")
    return adopter


def save(adopter: Adopter, session: Session) -> Adopter:
    # Je commit et je transforme la violation d'unicité de l'email en 409 Conflict.
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=409, detail="Cet email est déjà utilisé")
    session.refresh(adopter)
    return adopter


@router.get("", response_model=list[AdopterRead])
def list_adopters(session: Session = Depends(get_session)):
    return session.exec(select(Adopter).order_by(Adopter.last_name)).all()


@router.get("/{adopter_id}", response_model=AdopterReadWithAnimals)
def read_adopter(adopter_id: int, session: Session = Depends(get_session)):
    # Grâce à la relation, adopter.animals est chargé par l'ORM sans écrire de JOIN.
    return get_adopter_or_404(adopter_id, session)


@router.post("", response_model=AdopterRead, status_code=status.HTTP_201_CREATED)
def create_adopter(data: AdopterCreate, session: Session = Depends(get_session)):
    adopter = Adopter.model_validate(data)
    session.add(adopter)
    return save(adopter, session)


@router.patch("/{adopter_id}", response_model=AdopterRead)
def update_adopter(adopter_id: int, data: AdopterUpdate, session: Session = Depends(get_session)):
    adopter = get_adopter_or_404(adopter_id, session)
    adopter.sqlmodel_update(data.model_dump(exclude_unset=True))
    return save(adopter, session)


@router.delete("/{adopter_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_adopter(adopter_id: int, session: Session = Depends(get_session)):
    adopter = get_adopter_or_404(adopter_id, session)
    # Je refuse de supprimer un adoptant qui a des animaux : sinon ils pointeraient vers rien.
    if adopter.animals:
        raise HTTPException(status_code=409, detail="Cet adoptant a des animaux, suppression impossible")
    session.delete(adopter)
    session.commit()
