from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.database import create_db_and_tables
from app.routers import adopters, animals
from app.seed import seed


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Au démarrage du serveur, je crée les tables puis j'insère les données de démo.
    create_db_and_tables()
    seed()
    yield


app = FastAPI(
    title="Refuge animalier API",
    description="API REST de gestion d'un refuge : animaux et adoptants.",
    version="1.0.0",
    lifespan=lifespan,
)

# Je branche mes routeurs : chaque ressource a son propre fichier.
app.include_router(animals.router)
app.include_router(adopters.router)

# Je sers le front (HTML/CSS/JS) depuis le même serveur : pas de souci de CORS.
app.mount("/app", StaticFiles(directory="static", html=True), name="static")


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/app/")
