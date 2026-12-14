from datetime import date

from sqlmodel import Session, select

from app.database import engine
from app.models import Adopter, Animal, AnimalStatus, Species


def seed() -> None:
    # Je n'insère les données de démo que si la base est vide.
    with Session(engine) as session:
        if session.exec(select(Animal)).first():
            return

        alice = Adopter(first_name="Alice", last_name="Martin", email="alice.martin@example.com", phone="0601020304")
        karim = Adopter(first_name="Karim", last_name="Benali", email="karim.benali@example.com")

        session.add_all([
            alice,
            karim,
            Animal(name="Rex", species=Species.chien, breed="Berger allemand", age=4,
                   description="Joueur et très fidèle.", arrival_date=date(2026, 9, 12)),
            Animal(name="Mina", species=Species.chat, breed="Européen", age=2,
                   description="Calme, aime les câlins.", arrival_date=date(2026, 10, 3)),
            Animal(name="Caramel", species=Species.lapin, age=1, status=AnimalStatus.reserve,
                   arrival_date=date(2026, 11, 20)),
            Animal(name="Oslo", species=Species.chat, breed="Maine coon", age=6,
                   status=AnimalStatus.adopte, adopter=alice, arrival_date=date(2026, 6, 1)),
        ])
        session.commit()
