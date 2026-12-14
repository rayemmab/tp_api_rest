# 🐾 Refuge animalier — API REST

TP : API REST de gestion d'un refuge (animaux et adoptants) avec **FastAPI**, l'ORM **SQLModel** et **SQLite**, plus un petit front HTML/JS.

Le cours complet est dans [`COURS.md`](COURS.md).

## Lancer le projet

```bash
python -m venv .venv
.venv\Scripts\activate.bat        # cmd (PowerShell : .venv\Scripts\Activate.ps1)
pip install -r requirements.txt
uvicorn app.main:app --reload
```

- Front : http://localhost:8000
- Documentation de l'API : http://localhost:8000/docs

## Tests

```bash
pytest
```
