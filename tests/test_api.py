import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.database import get_session
from app.main import app


@pytest.fixture
def client():
    # Je teste sur une base en mémoire, neuve à chaque test : la vraie base reste intacte.
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    SQLModel.metadata.create_all(engine)

    def get_test_session():
        with Session(engine) as session:
            yield session

    # Je remplace la dépendance get_session par ma session de test.
    app.dependency_overrides[get_session] = get_test_session
    yield TestClient(app)
    app.dependency_overrides.clear()


REX = {"name": "Rex", "species": "chien", "age": 4}
ALICE = {"first_name": "Alice", "last_name": "Martin", "email": "alice@example.com"}


def test_create_and_read_animal(client):
    response = client.post("/animals", json=REX)
    assert response.status_code == 201
    animal = response.json()
    assert animal["id"] == 1
    assert animal["status"] == "disponible"  # valeur par défaut

    response = client.get(f"/animals/{animal['id']}")
    assert response.status_code == 200
    assert response.json()["name"] == "Rex"


def test_validation_error_returns_422(client):
    response = client.post("/animals", json={"name": "", "species": "dragon", "age": -1})
    assert response.status_code == 422


def test_unknown_animal_returns_404(client):
    assert client.get("/animals/999").status_code == 404


def test_list_with_filters(client):
    client.post("/animals", json=REX)
    client.post("/animals", json={"name": "Mina", "species": "chat", "age": 2})
    assert len(client.get("/animals").json()) == 2
    assert [a["name"] for a in client.get("/animals?species=chat").json()] == ["Mina"]
    assert [a["name"] for a in client.get("/animals?search=re").json()] == ["Rex"]


def test_patch_only_changes_sent_fields(client):
    client.post("/animals", json=REX)
    response = client.patch("/animals/1", json={"age": 5})
    assert response.json()["age"] == 5
    assert response.json()["name"] == "Rex"


def test_put_requires_all_fields(client):
    client.post("/animals", json=REX)
    assert client.put("/animals/1", json={"age": 5}).status_code == 422
    response = client.put("/animals/1", json={"name": "Rexy", "species": "chien", "age": 5})
    assert response.status_code == 200
    assert response.json()["name"] == "Rexy"


def test_delete_animal(client):
    client.post("/animals", json=REX)
    assert client.delete("/animals/1").status_code == 204
    assert client.get("/animals/1").status_code == 404


def test_duplicate_email_returns_409(client):
    assert client.post("/adopters", json=ALICE).status_code == 201
    assert client.post("/adopters", json=ALICE).status_code == 409


def test_adoption_flow(client):
    client.post("/animals", json=REX)
    client.post("/adopters", json=ALICE)

    response = client.post("/animals/1/adopt", json={"adopter_id": 1})
    assert response.status_code == 200
    assert response.json()["status"] == "adopte"
    assert response.json()["adopter"]["email"] == "alice@example.com"

    # La relation fonctionne dans les deux sens.
    assert [a["name"] for a in client.get("/adopters/1").json()["animals"]] == ["Rex"]

    # Je ne peux pas adopter deux fois le même animal.
    assert client.post("/animals/1/adopt", json={"adopter_id": 1}).status_code == 409
    # Ni supprimer un adoptant qui a des animaux.
    assert client.delete("/adopters/1").status_code == 409


def test_status_change_detaches_adopter(client):
    client.post("/animals", json=REX)
    client.post("/adopters", json=ALICE)
    client.post("/animals/1/adopt", json={"adopter_id": 1})

    response = client.patch("/animals/1", json={"status": "disponible"})
    assert response.json()["adopter_id"] is None
    assert client.delete("/adopters/1").status_code == 204
