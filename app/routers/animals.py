from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select

from app.database import get_session
from app.models import (
    Adopter,
    AdoptionRequest,
    Animal,
    AnimalCreate,
    AnimalRead,
    AnimalReadWithAdopter,
    AnimalStatus,
    AnimalUpdate,
    Species,
)

router = APIRouter(prefix="/animals", tags=["Animaux"])


def detach_if_not_adopted(animal: Animal) -> None:
    # Règle métier : un animal qui n'est plus "adopté" n'a plus d'adoptant.
    if animal.status != AnimalStatus.adopte:
        animal.adopter_id = None


def get_animal_or_404(animal_id: int, session: Session) -> Animal:
    # Je centralise la recherche : si l'animal n'existe pas, je renvoie un 404.
    animal = session.get(Animal, animal_id)
    if not animal:
        raise HTTPException(status_code=404, detail="Animal introuvable")
    return animal


@router.get("", response_model=list[AnimalRead])
def list_animals(
    status_filter: AnimalStatus | None = Query(default=None, alias="status"),
    species: Species | None = None,
    search: str | None = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    session: Session = Depends(get_session),
):
    # Je construis la requête petit à petit selon les filtres reçus en query string.
    query = select(Animal)
    if status_filter:
        query = query.where(Animal.status == status_filter)
    if species:
        query = query.where(Animal.species == species)
    if search:
        query = query.where(Animal.name.ilike(f"%{search}%"))
    return session.exec(query.order_by(Animal.id).offset(offset).limit(limit)).all()


@router.get("/{animal_id}", response_model=AnimalReadWithAdopter)
def read_animal(animal_id: int, session: Session = Depends(get_session)):
    return get_animal_or_404(animal_id, session)


@router.post("", response_model=AnimalRead, status_code=status.HTTP_201_CREATED)
def create_animal(data: AnimalCreate, session: Session = Depends(get_session)):
    # Je convertis le schéma reçu en objet ORM, puis je l'enregistre.
    animal = Animal.model_validate(data)
    session.add(animal)
    session.commit()
    session.refresh(animal)  # je récupère l'id généré par la base
    return animal


@router.put("/{animal_id}", response_model=AnimalRead)
def replace_animal(animal_id: int, data: AnimalCreate, session: Session = Depends(get_session)):
    # PUT : je remplace TOUTE la ressource, donc j'exige tous les champs.
    animal = get_animal_or_404(animal_id, session)
    animal.sqlmodel_update(data.model_dump())
    detach_if_not_adopted(animal)
    session.commit()
    session.refresh(animal)
    return animal


@router.patch("/{animal_id}", response_model=AnimalRead)
def update_animal(animal_id: int, data: AnimalUpdate, session: Session = Depends(get_session)):
    # PATCH : je ne modifie que les champs réellement envoyés.
    animal = get_animal_or_404(animal_id, session)
    animal.sqlmodel_update(data.model_dump(exclude_unset=True))
    detach_if_not_adopted(animal)
    session.commit()
    session.refresh(animal)
    return animal


@router.delete("/{animal_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_animal(animal_id: int, session: Session = Depends(get_session)):
    animal = get_animal_or_404(animal_id, session)
    session.delete(animal)
    session.commit()
    # 204 : succès, mais je ne renvoie aucun contenu.


@router.post("/{animal_id}/adopt", response_model=AnimalReadWithAdopter)
def adopt_animal(animal_id: int, data: AdoptionRequest, session: Session = Depends(get_session)):
    # Action métier : je relie un animal disponible à un adoptant.
    animal = get_animal_or_404(animal_id, session)
    if animal.status == AnimalStatus.adopte:
        raise HTTPException(status_code=409, detail="Cet animal est déjà adopté")
    adopter = session.get(Adopter, data.adopter_id)
    if not adopter:
        raise HTTPException(status_code=404, detail="Adoptant introuvable")
    animal.adopter = adopter  # l'ORM remplit adopter_id pour moi
    animal.status = AnimalStatus.adopte
    session.commit()
    session.refresh(animal)
    return animal
