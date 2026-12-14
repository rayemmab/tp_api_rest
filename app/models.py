from datetime import date
from enum import Enum

from pydantic import EmailStr
from sqlmodel import Field, Relationship, SQLModel


class Species(str, Enum):
    chien = "chien"
    chat = "chat"
    lapin = "lapin"
    autre = "autre"


class AnimalStatus(str, Enum):
    disponible = "disponible"
    reserve = "reserve"
    adopte = "adopte"


# ---------- Adoptant ----------

class AdopterBase(SQLModel):
    # Je regroupe ici les champs communs à la création, la lecture et la table.
    first_name: str = Field(min_length=1, max_length=50)
    last_name: str = Field(min_length=1, max_length=50)
    email: EmailStr = Field(index=True, unique=True)
    phone: str | None = Field(default=None, max_length=20)


class Adopter(AdopterBase, table=True):
    # table=True : cette classe devient une vraie table SQL.
    id: int | None = Field(default=None, primary_key=True)
    # Côté "1" de la relation 1-N : un adoptant possède plusieurs animaux.
    animals: list["Animal"] = Relationship(back_populates="adopter")


class AdopterCreate(AdopterBase):
    pass


class AdopterUpdate(SQLModel):
    # Tout est optionnel : je ne modifie que ce qu'on m'envoie (PATCH).
    first_name: str | None = Field(default=None, min_length=1, max_length=50)
    last_name: str | None = Field(default=None, min_length=1, max_length=50)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=20)


class AdopterRead(AdopterBase):
    id: int


# ---------- Animal ----------

class AnimalBase(SQLModel):
    name: str = Field(min_length=1, max_length=50)
    species: Species
    breed: str | None = Field(default=None, max_length=50)
    age: int = Field(ge=0, le=40)
    description: str | None = Field(default=None, max_length=500)
    status: AnimalStatus = AnimalStatus.disponible
    arrival_date: date = Field(default_factory=date.today)


class Animal(AnimalBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    # Clé étrangère : côté "N" de la relation, l'animal pointe vers son adoptant.
    adopter_id: int | None = Field(default=None, foreign_key="adopter.id")
    adopter: Adopter | None = Relationship(back_populates="animals")


class AnimalCreate(AnimalBase):
    pass


class AnimalUpdate(SQLModel):
    name: str | None = Field(default=None, min_length=1, max_length=50)
    species: Species | None = None
    breed: str | None = Field(default=None, max_length=50)
    age: int | None = Field(default=None, ge=0, le=40)
    description: str | None = Field(default=None, max_length=500)
    status: AnimalStatus | None = None
    arrival_date: date | None = None


class AnimalRead(AnimalBase):
    id: int
    adopter_id: int | None


# Je définis les lectures "avec relation" à la fin, quand les deux classes existent.
class AnimalReadWithAdopter(AnimalRead):
    adopter: AdopterRead | None = None


class AdopterReadWithAnimals(AdopterRead):
    animals: list[AnimalRead] = []


class AdoptionRequest(SQLModel):
    adopter_id: int
