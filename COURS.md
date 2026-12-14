# Cours : construire une API REST avec un ORM

### Fil rouge : le Refuge animalier (FastAPI + SQLModel + SQLite)

---

## Sommaire

0. [Comment utiliser ce cours](#0-comment-utiliser-ce-cours)
1. [C'est quoi une API ?](#1-cest-quoi-une-api-)
2. [HTTP, le langage du web](#2-http-le-langage-du-web)
3. [REST : concevoir une bonne API](#3-rest--concevoir-une-bonne-api)
4. [L'ORM : parler à la base en objets](#4-lorm--parler-à-la-base-en-objets)
5. [Notre stack technique](#5-notre-stack-technique)
6. [Le TP pas à pas (étapes 0 à 11)](#6-le-tp-pas-à-pas)
7. [Tester une API](#7-tester-une-api)
8. [Bonnes pratiques et sécurité](#8-bonnes-pratiques-et-sécurité)
9. [Pour aller plus loin](#9-pour-aller-plus-loin)
10. [Glossaire](#10-glossaire)
11. [Quiz de révision (avec corrigé)](#11-quiz-de-révision)

---

## 0. Comment utiliser ce cours

Le projet de ce dépôt est **la correction**. Le but n'est pas de le lire, mais de **le refaire soi-même**, étape par étape (partie 6), en comprenant chaque ligne.

**Méthode conseillée pour chaque étape :**

1. Lire l'objectif et la théorie liée.
2. Écrire le code **à la main** (pas de copier-coller : c'est en tapant qu'on retient).
3. Lancer, tester, casser volontairement, observer l'erreur.
4. Répondre aux questions « ✅ Je vérifie que j'ai compris ».
5. Comparer avec la correction du dépôt.

**Planning proposé pour la semaine :**

| Jour | Contenu | Étapes |
|---|---|---|
| Lundi | Théorie : API, HTTP, REST. Mise en place, premier endpoint | Parties 1 à 3, étapes 0 et 1 |
| Mardi | ORM, base de données, premier modèle, CRUD complet des animaux | Partie 4, étapes 2 à 4 |
| Mercredi | Validation, erreurs, relation 1-N, adoptants, action « adopter » | Étapes 5 à 7 |
| Jeudi | Filtres et pagination, front en JavaScript | Étapes 8 et 9 |
| Vendredi | Tests automatisés, Git, GitHub, quiz final | Étapes 10 et 11, partie 11 |

---

## 1. C'est quoi une API ?

### 1.1 Définition

**API** = *Application Programming Interface*, ou « interface de programmation ». C'est un **contrat** qui dit comment un programme peut demander des choses à un autre programme.

Analogie du **restaurant** :

| Restaurant | Informatique |
|---|---|
| Le client | Le **client** (navigateur, appli mobile, autre serveur) |
| Le menu | La **documentation** de l'API (ce qu'on a le droit de demander) |
| Le serveur qui prend la commande | L'**API** |
| La cuisine | La **logique métier** et la **base de données** |

Le client ne va jamais en cuisine : il passe toujours par le serveur, et il doit commander ce qui est au menu. C'est exactement le rôle d'une API : **cacher l'intérieur** et **exposer des opérations bien définies**.

### 1.2 Une API web

Une **API web** est une API à laquelle on parle via **HTTP**, comme un site web. La différence avec un site, c'est qu'elle ne renvoie pas une page HTML jolie à lire pour un humain, mais des **données brutes**, presque toujours en **JSON**, destinées à un programme.

```
  Navigateur / app mobile / Postman            Serveur
 ┌─────────────────────────────┐           ┌──────────────────────┐
 │                             │  requête  │  API (FastAPI)       │
 │   fetch("/animals")   ──────┼──────────▶│     │                │
 │                             │           │     ▼                │
 │                             │           │  ORM (SQLModel)      │
 │                             │           │     │                │
 │                             │  réponse  │     ▼                │
 │   [ {...}, {...} ]   ◀──────┼───────────│  Base SQLite         │
 └─────────────────────────────┘   JSON    └──────────────────────┘
```

### 1.3 Pourquoi séparer le front et l'API ?

- **Un seul back pour plusieurs fronts** : le même `/animals` peut servir un site web, une app mobile et un partenaire externe.
- **Chaque équipe avance de son côté** : le front et le back se mettent d'accord sur le contrat (les URL et le JSON), puis travaillent en parallèle.
- **Testable** : on peut tester l'API sans aucune interface graphique.

### 1.4 Le format JSON

JSON (*JavaScript Object Notation*) est le format d'échange standard :

```json
{
  "id": 2,
  "name": "Rex",
  "species": "chien",
  "age": 4,
  "breed": null,
  "vaccinated": true,
  "tags": ["joueur", "fidèle"]
}
```

Types possibles : objet `{}`, tableau `[]`, chaîne `"..."`, nombre, booléen `true`/`false`, et `null`. C'est tout : **pas de date native** (on utilise une chaîne au format ISO 8601 : `"2026-09-12"`).

> ✅ **Je vérifie que j'ai compris**
> - Quelle différence entre un site web et une API web ?
> - Pourquoi une app mobile et un site peuvent-ils partager la même API ?

---

## 2. HTTP, le langage du web

### 2.1 Requête et réponse

HTTP fonctionne toujours en **requête → réponse**. C'est le client qui parle en premier, et le serveur répond une seule fois.

**Une requête HTTP** (ce que le navigateur envoie quand on crée un animal) :

```http
POST /animals HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{"name": "Rex", "species": "chien", "age": 4}
```

Elle contient :

1. **La méthode** (`POST`) : ce que je veux faire.
2. **Le chemin** (`/animals`) : sur quelle ressource.
3. **Les en-têtes** (*headers*) : des métadonnées. Par exemple `Content-Type` dit dans quel format est le corps.
4. **Le corps** (*body*) : les données. Il est optionnel : un `GET` n'en a pas.

**La réponse HTTP** :

```http
HTTP/1.1 201 Created
Content-Type: application/json

{"id": 5, "name": "Rex", "species": "chien", "age": 4, "status": "disponible", ...}
```

Elle contient un **code de statut** (`201`), des en-têtes et un corps.

### 2.2 Les méthodes (verbes) HTTP

| Méthode | Rôle | A un corps ? | Sûre ? | Idempotente ? |
|---|---|---|---|---|
| `GET` | Lire | Non | ✅ | ✅ |
| `POST` | Créer, ou déclencher une action | Oui | ❌ | ❌ |
| `PUT` | Remplacer entièrement | Oui | ❌ | ✅ |
| `PATCH` | Modifier partiellement | Oui | ❌ | ❌ (en théorie) |
| `DELETE` | Supprimer | Non | ❌ | ✅ |

- **Sûre** : la méthode ne modifie rien côté serveur. On peut appeler `GET` 1 000 fois sans danger.
- **Idempotente** : l'appeler 1 fois ou 10 fois donne **le même état final**.
  - `DELETE /animals/3` deux fois : le premier supprime, le second renvoie 404, mais l'état final est le même (l'animal n'existe plus). C'est idempotent.
  - `POST /animals` deux fois crée **deux** animaux. Ce n'est pas idempotent.

> 💡 Pourquoi c'est important ? Si le réseau coupe, un client peut **renvoyer** une requête idempotente sans risque. Un `POST`, non : on risque un doublon.

### 2.3 Les codes de statut

Le premier chiffre donne la famille :

| Famille | Sens | Mnémotechnique |
|---|---|---|
| `2xx` | Succès | « Tout va bien » |
| `3xx` | Redirection | « Va voir ailleurs » |
| `4xx` | Erreur **du client** | « C'est ta faute » |
| `5xx` | Erreur **du serveur** | « C'est ma faute » |

Les codes utilisés dans notre projet :

| Code | Nom | Quand on l'utilise dans le refuge |
|---|---|---|
| `200` | OK | Lecture ou modification réussie |
| `201` | Created | Animal ou adoptant créé (`POST`) |
| `204` | No Content | Suppression réussie : rien à renvoyer |
| `307` | Temporary Redirect | `/` redirige vers `/app/` |
| `404` | Not Found | `GET /animals/999` : l'animal n'existe pas |
| `409` | Conflict | Email déjà utilisé, animal déjà adopté, adoptant qui a encore des animaux |
| `422` | Unprocessable Entity | Données invalides (âge négatif, espèce inconnue…) |
| `500` | Internal Server Error | Bug dans notre code (à ne jamais provoquer volontairement) |

Autres codes à connaître : `400` Bad Request (requête mal formée), `401` Unauthorized (pas authentifié), `403` Forbidden (authentifié mais pas autorisé).

> ⚠️ **Erreur classique** : renvoyer `200` avec `{"error": "not found"}` dans le corps. Le code HTTP **est** l'information. Le client doit pouvoir savoir si ça a marché sans lire le corps.

### 2.4 Paramètres : chemin, query string, corps

Il y a trois endroits pour envoyer de l'information :

```
GET /animals/42                        ← paramètre de CHEMIN : identifie UNE ressource
GET /animals?species=chat&limit=10     ← paramètres de REQUÊTE (query string) : filtrer, trier, paginer
POST /animals   {"name": "Rex", ...}   ← CORPS : les données à créer ou modifier
```

**Règle simple** : le chemin dit **qui**, la query string dit **comment** je veux la liste, le corps contient **le contenu**.

> ✅ **Je vérifie que j'ai compris**
> - Quel code renvoyer si on crée un adoptant avec un email déjà pris ?
> - `PUT` est-il idempotent ? Et `POST` ? Pourquoi ?
> - Où mettre le filtre « seulement les chats » : chemin, query ou corps ?

---

## 3. REST : concevoir une bonne API

### 3.1 Définition

**REST** (*REpresentational State Transfer*) est un **style d'architecture** défini par Roy Fielding en 2000. Ce n'est ni un protocole ni une bibliothèque : c'est un ensemble de **principes**. Une API qui les respecte est dite **RESTful**.

### 3.2 Les grands principes

1. **Tout est ressource.** Une ressource est une « chose » du domaine : un animal, un adoptant. Chacune a une **URI** unique (`/animals/2`).
2. **On manipule les ressources avec les verbes HTTP standard.** C'est la méthode qui dit l'action, pas l'URL.
3. **Représentations.** On n'échange pas l'objet lui-même, mais une représentation (ici en JSON).
4. **Sans état (*stateless*).** Chaque requête contient tout ce qu'il faut pour être comprise. Le serveur ne garde pas de « session de conversation » entre deux requêtes.
5. **Interface uniforme.** Les mêmes conventions partout : si on sait utiliser `/animals`, on sait utiliser `/adopters`.
6. **Client-serveur.** Le front et le back sont séparés (voir partie 1.3).

### 3.3 Nommer les URL

| ✅ Bien | ❌ Mal | Pourquoi |
|---|---|---|
| `GET /animals` | `GET /getAllAnimals` | Le verbe est déjà dans la méthode HTTP |
| `POST /animals` | `POST /animals/create` | Pareil |
| `DELETE /animals/3` | `GET /deleteAnimal?id=3` | Un `GET` ne doit **jamais** modifier les données |
| `/animals` (pluriel) | `/animal` | Convention : la collection est au pluriel |
| `/adopters/1/animals` | `/animalsOfAdopter?id=1` | La hiérarchie se lit dans l'URL |

### 3.4 Le CRUD mappé sur HTTP

**CRUD** = *Create, Read, Update, Delete*, les 4 opérations de base sur des données.

| CRUD | HTTP | URL | SQL équivalent |
|---|---|---|---|
| Create | `POST` | `/animals` | `INSERT INTO animal ...` |
| Read (tous) | `GET` | `/animals` | `SELECT * FROM animal` |
| Read (un) | `GET` | `/animals/{id}` | `SELECT * FROM animal WHERE id = ?` |
| Update (complet) | `PUT` | `/animals/{id}` | `UPDATE animal SET (tous les champs) ...` |
| Update (partiel) | `PATCH` | `/animals/{id}` | `UPDATE animal SET age = ? ...` |
| Delete | `DELETE` | `/animals/{id}` | `DELETE FROM animal WHERE id = ?` |

### 3.5 PUT ou PATCH ?

Rex a `{"name": "Rex", "species": "chien", "age": 4, "breed": "Berger"}`.

- `PATCH /animals/2` avec `{"age": 5}` : **seul l'âge change**. La race reste « Berger ».
- `PUT /animals/2` avec `{"name": "Rex", "species": "chien", "age": 5}` : la ressource est **remplacée** par ce qui est envoyé. La race n'a pas été envoyée, donc elle repasse à sa valeur par défaut (`null`).
- `PUT /animals/2` avec seulement `{"age": 5}` donne **422**, car il manque des champs obligatoires.

Dans notre projet, on a les deux pour comprendre la différence. Le front utilise `PATCH`.

### 3.6 Et les actions qui ne sont pas du CRUD ?

« Adopter un animal », ce n'est pas vraiment créer, lire, modifier ou supprimer. Deux écoles :

- **Option A** : `PATCH /animals/2` avec `{"status": "adopte", "adopter_id": 1}`. Le client doit alors connaître toutes les règles métier.
- **Option B (notre choix)** : `POST /animals/2/adopt` avec `{"adopter_id": 1}`. On crée une **action explicite**, et le serveur applique les règles : vérifier que l'animal n'est pas déjà adopté, que l'adoptant existe, puis mettre à jour le statut.

L'option B est plus sûre : la logique métier reste **côté serveur**, jamais dans le front.

### 3.7 Pagination et filtres

Une liste peut contenir 100 000 éléments. On ne renvoie jamais tout d'un coup :

```
GET /animals?offset=0&limit=20    ← page 1
GET /animals?offset=20&limit=20   ← page 2
GET /animals?status=disponible&species=chat&search=mi
```

> ✅ **Je vérifie que j'ai compris**
> - Que veut dire *stateless* ?
> - Corrige cette URL : `POST /createAdopter`.
> - Pourquoi l'adoption est-elle un `POST /animals/{id}/adopt` plutôt qu'un `PATCH` ?

---

## 4. L'ORM : parler à la base en objets

### 4.1 Le problème

Une base relationnelle stocke des **tables** (lignes et colonnes). Notre code Python manipule des **objets** (classes et attributs). Sans ORM, on écrit du SQL à la main :

```python
cursor.execute("SELECT id, name, species, age FROM animal WHERE id = ?", (animal_id,))
row = cursor.fetchone()
animal = {"id": row[0], "name": row[1], "species": row[2], "age": row[3]}  # à la main, pour chaque requête…
```

C'est répétitif, facile à casser (on oublie une colonne ou on inverse deux index), et dangereux si on concatène des chaînes (injection SQL).

### 4.2 La solution : l'ORM

**ORM** = *Object-Relational Mapping*. Il fait la traduction automatique **classe ↔ table** :

| Monde objet (Python) | Monde relationnel (SQL) |
|---|---|
| Une classe `Animal` | Une table `animal` |
| Un attribut `name: str` | Une colonne `name VARCHAR` |
| Une instance `Animal(name="Rex")` | Une ligne |
| Un attribut `animal.adopter` | Une clé étrangère `adopter_id` et une jointure |

Avec l'ORM :

```python
animal = session.get(Animal, animal_id)      # SELECT ... WHERE id = ?
animal.age = 5                               # (en mémoire)
session.commit()                             # UPDATE animal SET age = 5 WHERE id = ?
```

ORM connus : **SQLAlchemy** et **SQLModel** (Python), **Doctrine** (PHP/Symfony), **Eloquent** (Laravel), **Hibernate/JPA** (Java), **Prisma** et **TypeORM** (JavaScript), **Entity Framework** (C#). Les concepts qui suivent sont **les mêmes partout**.

### 4.3 Concepts clés

#### L'*engine* (moteur)

C'est la connexion à la base : quel type de base, et où elle se trouve.

```python
engine = create_engine("sqlite:///./refuge.db")
```

Pour passer à PostgreSQL, on change seulement cette URL : `postgresql://user:pwd@localhost/refuge`. Le reste du code ne bouge pas. C'est un des grands avantages de l'ORM.

#### La *session* (et l'*unit of work*)

La session est un **espace de travail**. On y ajoute, modifie et supprime des objets en mémoire, puis on valide tout d'un coup :

```python
session.add(animal)       # « je prévois d'insérer cet animal »
session.delete(autre)     # « je prévois de supprimer celui-là »
session.commit()          # ⚡ tout part en base, dans UNE transaction
session.refresh(animal)   # je relis l'objet (pour récupérer l'id généré, par exemple)
```

Si une erreur survient, `session.rollback()` annule tout ce qui n'a pas été validé. C'est ce qu'on fait quand l'email d'un adoptant est déjà pris.

#### Les requêtes

```python
from sqlmodel import select

select(Animal)                                         # SELECT * FROM animal
select(Animal).where(Animal.species == "chat")         # ... WHERE species = 'chat'
select(Animal).where(Animal.name.ilike("%re%"))        # ... WHERE name LIKE '%re%' (insensible à la casse)
select(Animal).order_by(Animal.id).offset(20).limit(10)

session.exec(query).all()      # liste de résultats
session.exec(query).first()    # premier résultat ou None
session.get(Animal, 3)         # raccourci : par clé primaire
```

L'ORM utilise des **requêtes paramétrées** : il est **protégé contre l'injection SQL** par construction.

#### Les relations

Notre modèle de données :

```
┌──────────────────┐          ┌──────────────────────┐
│     adopter      │          │        animal        │
├──────────────────┤          ├──────────────────────┤
│ id (PK)          │◀─────────┤ adopter_id (FK)      │
│ first_name       │  1    N  │ id (PK)              │
│ last_name        │          │ name, species, age…  │
│ email (unique)   │          │ status               │
│ phone            │          │ arrival_date         │
└──────────────────┘          └──────────────────────┘
```

- **PK** (*Primary Key*, clé primaire) : identifiant unique de la ligne.
- **FK** (*Foreign Key*, clé étrangère) : colonne qui pointe vers la PK d'une autre table.
- **1-N** : un adoptant a **plusieurs** animaux, un animal a **au plus un** adoptant. La FK est toujours **du côté N**, donc dans `animal`.

Les trois types de relations :

| Type | Exemple | Mise en œuvre |
|---|---|---|
| 1-1 | Un adoptant a un dossier | FK unique |
| **1-N** | Un adoptant a plusieurs animaux | FK côté N (**notre cas**) |
| N-N | Un animal a plusieurs vétérinaires et inversement | Table d'association (bonus, partie 9) |

En SQLModel, la relation se déclare des deux côtés :

```python
class Adopter(..., table=True):
    animals: list["Animal"] = Relationship(back_populates="adopter")

class Animal(..., table=True):
    adopter_id: int | None = Field(default=None, foreign_key="adopter.id")   # la vraie colonne
    adopter: Adopter | None = Relationship(back_populates="animals")         # l'objet, pratique
```

Ensuite, on navigue sans écrire de jointure : `animal.adopter.email`, `len(adopter.animals)`.

#### Le piège N+1

```python
for adopter in session.exec(select(Adopter)).all():   # 1 requête
    print(len(adopter.animals))                       # + 1 requête PAR adoptant
```

Avec 100 adoptants, cela fait 101 requêtes. Par défaut, l'ORM charge les relations **paresseusement** (*lazy loading*). Sur un gros volume, on demande un chargement anticipé (`selectinload`). À connaître pour plus tard, pas grave pour notre TP.

#### Les migrations

`SQLModel.metadata.create_all(engine)` crée les tables **qui n'existent pas**, mais ne **modifie jamais** une table existante. Si on ajoute une colonne à un modèle, la base ne suit pas : en TP, on supprime `refuge.db`. En entreprise, on utilise un outil de **migrations** (Alembic en Python, Doctrine Migrations en PHP) qui versionne les changements de schéma comme Git versionne le code.

### 4.4 Avantages et limites

| ✅ Avantages | ⚠️ Limites |
|---|---|
| Moins de code répétitif | Masque le SQL : on peut écrire des requêtes lentes sans s'en rendre compte |
| Protection contre l'injection SQL | Courbe d'apprentissage (session, lazy loading…) |
| Indépendance vis-à-vis de la base | Les requêtes très complexes restent plus simples en SQL brut |
| Validation et typage | |

> 💡 Un bon développeur connaît **les deux** : il utilise l'ORM au quotidien et sait lire le SQL qu'il génère. Astuce : `create_engine(..., echo=True)` affiche chaque requête SQL dans la console. Essaie-le !

> ✅ **Je vérifie que j'ai compris**
> - Que se passe-t-il entre `session.add()` et `session.commit()` ?
> - Dans une relation 1-N, de quel côté se trouve la clé étrangère ?
> - Pourquoi l'ORM protège-t-il de l'injection SQL ?

---

## 5. Notre stack technique

| Outil | Rôle | Pourquoi ce choix |
|---|---|---|
| **Python 3** | Langage | Lisible, idéal pour apprendre |
| **FastAPI** | Framework web : routes, requêtes, réponses | Peu de code, validation automatique, Swagger intégré |
| **Pydantic** | Validation des données (utilisé par FastAPI) | Les types Python deviennent des règles de validation |
| **SQLModel** | ORM | Basé sur SQLAlchemy et Pydantic : **une seule classe** sert de table SQL et de schéma de validation |
| **SQLite** | Base de données | Un simple fichier, zéro installation |
| **Uvicorn** | Serveur ASGI qui exécute l'application | C'est lui qui écoute sur le port 8000 |
| **pytest** | Tests automatisés | Standard en Python |
| **HTML/CSS/JS natif** | Front | Pas de framework : on voit directement `fetch` |

### 5.1 Pourquoi plusieurs « versions » d'un même modèle ?

Dans `models.py`, on trouve `AnimalBase`, `Animal`, `AnimalCreate`, `AnimalUpdate`, `AnimalRead`… Pourquoi autant de classes ?

Parce que **ce que le client envoie ≠ ce qui est stocké ≠ ce qu'on renvoie** :

| Classe | Rôle | Particularité |
|---|---|---|
| `AnimalBase` | Champs communs | Évite de se répéter |
| `Animal` (`table=True`) | **La table SQL** | Contient `id` et `adopter_id` |
| `AnimalCreate` | Ce que le client envoie pour **créer** | **Pas d'`id`** : c'est la base qui le génère |
| `AnimalUpdate` | Ce que le client envoie pour **modifier** (`PATCH`) | **Tout est optionnel** |
| `AnimalRead` | Ce que l'API **renvoie** | Contient l'`id` |
| `AnimalReadWithAdopter` | Lecture enrichie | Inclut l'objet `adopter` |

Ce découpage protège l'API. Un client ne peut pas forcer `{"id": 999}` ni `{"adopter_id": 3}` à la création. Et si un jour on ajoute un champ privé (un mot de passe, par exemple), il n'apparaît jamais dans les réponses.

---

## 6. Le TP pas à pas

> Pour chaque étape : **objectif**, puis **code**, puis **test**, puis **questions**. Le code ci-dessous est la version de l'étape ; la version finale est dans le dépôt.

### Étape 0 : Mise en place

**Objectif :** un environnement Python isolé avec les bonnes bibliothèques.

```bash
mkdir tp_api_rest && cd tp_api_rest
python -m venv .venv
```

Activer l'environnement virtuel :

| Terminal | Commande |
|---|---|
| Invite de commandes (cmd) | `.venv\Scripts\activate.bat` |
| PowerShell | `.venv\Scripts\Activate.ps1` |
| Git Bash | `source .venv/Scripts/activate` |
| macOS / Linux | `source .venv/bin/activate` |

```bash
pip install fastapi uvicorn sqlmodel email-validator pytest httpx2
pip freeze > requirements.txt
```

> ⚠️ **Comment savoir si le venv est actif ?** Le début de la ligne du terminal affiche `(.venv)`. S'il n'y est pas, `python` et `uvicorn` sont ceux du système (ou d'Anaconda), qui n'ont pas nos bibliothèques. On obtient alors `ModuleNotFoundError: No module named 'fastapi'`. C'est **l'erreur n°1 des débutants en Python**. La commande `where python` (cmd) ou `Get-Command python` (PowerShell) montre quel Python est utilisé.
>
> 🛟 Commande de secours, qui marche même sans activer le venv : `.venv\Scripts\python -m uvicorn app.main:app --reload`.

> 💡 **Pourquoi un venv ?** Chaque projet a ses propres versions de bibliothèques, sans polluer le Python du système ni casser un autre projet. Le dossier `.venv` ne va **jamais** sur Git : on partage le `requirements.txt`, et chacun recrée son venv.

Arborescence à créer :

```
app/__init__.py          (fichier vide : fait de app un « package » Python)
app/routers/__init__.py  (vide aussi)
static/
tests/
```

### Étape 1 : Hello API

**Objectif :** un premier endpoint qui répond, et découvrir Swagger.

`app/main.py` :

```python
from fastapi import FastAPI

app = FastAPI(title="Refuge animalier API")


@app.get("/hello")
def hello(name: str = "monde"):
    # Je renvoie un dict : FastAPI le convertit automatiquement en JSON.
    return {"message": f"Bonjour {name} !"}
```

Lancer :

```bash
uvicorn app.main:app --reload
```

- `app.main` = le fichier `app/main.py` ; `:app` = la variable `app` dedans.
- `--reload` = redémarre tout seul quand on modifie le code.

**Tester :**

- http://localhost:8000/hello → `{"message": "Bonjour monde !"}`
- http://localhost:8000/hello?name=Ray → paramètre de query
- http://localhost:8000/docs → **Swagger** : clique sur la route, « Try it out », « Execute ».

> ✅ **Je vérifie que j'ai compris**
> - D'où vient la documentation `/docs` ? (Réponse : FastAPI la génère à partir des signatures de fonctions et des types.)
> - Que se passe-t-il avec `/hello?name=` suivi de rien ?

### Étape 2 : Connexion à la base

**Objectif :** configurer l'ORM.

`app/database.py` :

```python
from collections.abc import Generator
from sqlmodel import Session, SQLModel, create_engine

DATABASE_URL = "sqlite:///./refuge.db"
engine = create_engine(DATABASE_URL, echo=True, connect_args={"check_same_thread": False})


def create_db_and_tables() -> None:
    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session
```

- `echo=True` : affiche le SQL généré. **Laisse-le à `True` pendant le TP** pour voir ce que fait l'ORM.
- `get_session` est une **dépendance** : FastAPI l'appelle à chaque requête, donne la session à la route, puis exécute la fin du `with` (fermeture) après la réponse. Le `yield` permet ce « avant / après ».

### Étape 3 : Le premier modèle

**Objectif :** déclarer la table `animal`.

`app/models.py` (version simple de départ) :

```python
from datetime import date
from enum import Enum
from sqlmodel import Field, SQLModel


class Species(str, Enum):
    chien = "chien"
    chat = "chat"
    lapin = "lapin"
    autre = "autre"


class AnimalStatus(str, Enum):
    disponible = "disponible"
    reserve = "reserve"
    adopte = "adopte"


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


class AnimalCreate(AnimalBase):
    pass


class AnimalRead(AnimalBase):
    id: int
```

Points à remarquer :

- `str | None` signifie que le champ est **optionnel**, et peut valoir `null` en base.
- `Field(ge=0, le=40)` : *greater or equal* et *less or equal*. C'est une validation automatique.
- `Enum` : seules ces valeurs sont acceptées, sinon on obtient un 422.
- `id: int | None` avec `primary_key=True` : il vaut `None` avant l'insertion, puis la base attribue un id auto-incrémenté.
- `default_factory=date.today` : la fonction est appelée **à chaque création**. Écrire `default=date.today()` figerait la date au démarrage du serveur, c'est un piège classique.

Créer les tables au démarrage, dans `main.py` :

```python
from contextlib import asynccontextmanager
from app.database import create_db_and_tables


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()   # avant le démarrage
    yield                    # le serveur tourne
                             # (après le yield : code exécuté à l'arrêt)

app = FastAPI(title="Refuge animalier API", lifespan=lifespan)
```

**Tester :** relance le serveur. Le fichier `refuge.db` apparaît, et la console affiche `CREATE TABLE animal (...)`. Ouvre le fichier avec l'extension VS Code « SQLite Viewer » ou avec DB Browser for SQLite pour voir la table.

### Étape 4 : Le CRUD des animaux

**Objectif :** les 5 opérations, dans un routeur dédié.

`app/routers/animals.py` :

```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.database import get_session
from app.models import Animal, AnimalCreate, AnimalRead

router = APIRouter(prefix="/animals", tags=["Animaux"])


@router.get("", response_model=list[AnimalRead])
def list_animals(session: Session = Depends(get_session)):
    return session.exec(select(Animal)).all()


@router.get("/{animal_id}", response_model=AnimalRead)
def read_animal(animal_id: int, session: Session = Depends(get_session)):
    animal = session.get(Animal, animal_id)
    if not animal:
        raise HTTPException(status_code=404, detail="Animal introuvable")
    return animal


@router.post("", response_model=AnimalRead, status_code=status.HTTP_201_CREATED)
def create_animal(data: AnimalCreate, session: Session = Depends(get_session)):
    animal = Animal.model_validate(data)   # schéma reçu → objet ORM
    session.add(animal)
    session.commit()
    session.refresh(animal)                # récupère l'id généré
    return animal


@router.delete("/{animal_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_animal(animal_id: int, session: Session = Depends(get_session)):
    animal = session.get(Animal, animal_id)
    if not animal:
        raise HTTPException(status_code=404, detail="Animal introuvable")
    session.delete(animal)
    session.commit()
```

Brancher le routeur dans `main.py` :

```python
from app.routers import animals
app.include_router(animals.router)
```

Le vocabulaire FastAPI :

| Élément | Rôle |
|---|---|
| `@router.get("/{animal_id}")` | Associe une méthode et une URL à la fonction |
| `animal_id: int` | Présent dans l'URL, donc **paramètre de chemin**, converti en `int` (sinon 422) |
| `data: AnimalCreate` | Modèle Pydantic, donc lu dans le **corps JSON** et validé |
| `session = Depends(get_session)` | **Injection de dépendance** : FastAPI fournit la session |
| `response_model=AnimalRead` | Filtre et documente la réponse |
| `raise HTTPException(404, ...)` | Interrompt et renvoie l'erreur au client |

**Exercice :** écris toi-même `PATCH /animals/{id}` avant de regarder la correction. Indices :

1. Créer `AnimalUpdate`, où tous les champs sont optionnels.
2. `data.model_dump(exclude_unset=True)` ne donne **que** les champs envoyés par le client.
3. `animal.sqlmodel_update(dict)` applique ces champs à l'objet.

<details>
<summary>Correction</summary>

```python
@router.patch("/{animal_id}", response_model=AnimalRead)
def update_animal(animal_id: int, data: AnimalUpdate, session: Session = Depends(get_session)):
    animal = session.get(Animal, animal_id)
    if not animal:
        raise HTTPException(status_code=404, detail="Animal introuvable")
    animal.sqlmodel_update(data.model_dump(exclude_unset=True))
    session.commit()
    session.refresh(animal)
    return animal
```

Pour `PUT`, c'est presque pareil, avec `data: AnimalCreate` (tous les champs obligatoires) et `data.model_dump()` sans `exclude_unset`.
</details>

**Refactoring :** la recherche avec 404 est répétée partout. On la factorise dans `get_animal_or_404()`. Regarde la version finale : c'est le principe **DRY** (*Don't Repeat Yourself*).

### Étape 5 : Validation et erreurs

**Objectif :** comprendre ce que FastAPI fait gratuitement, et ce qu'il faut faire soi-même.

Dans Swagger, envoie `POST /animals` avec :

```json
{"name": "", "species": "dragon", "age": -1}
```

Réponse **422** :

```json
{
  "detail": [
    {"loc": ["body", "name"], "msg": "String should have at least 1 character", ...},
    {"loc": ["body", "species"], "msg": "Input should be 'chien', 'chat', 'lapin' or 'autre'", ...},
    {"loc": ["body", "age"], "msg": "Input should be greater than or equal to 0", ...}
  ]
}
```

On n'a écrit **aucun `if`** : les types et les `Field(...)` suffisent.

| Validation | Qui s'en charge |
|---|---|
| Format, type, longueur, bornes, valeurs autorisées | **Pydantic**, automatiquement (422) |
| Existence d'une ressource | **Nous** : `HTTPException(404)` |
| Règles métier (déjà adopté, email unique…) | **Nous** : `HTTPException(409)` |

> ⚠️ La validation côté front (`required`, `min` en HTML) est un **confort** pour l'utilisateur, jamais une **sécurité** : n'importe qui peut appeler l'API directement avec curl. **Le serveur doit toujours tout revalider.**

### Étape 6 : Les adoptants et la relation 1-N

**Objectif :** une deuxième ressource, liée à la première.

1. Ajouter dans `models.py` les classes `AdopterBase`, `Adopter`, `AdopterCreate`, `AdopterUpdate` et `AdopterRead`. L'email est déclaré ainsi :

   ```python
   email: EmailStr = Field(index=True, unique=True)
   ```

   `EmailStr` valide le format, `unique=True` crée une **contrainte d'unicité en base**, et `index=True` accélère les recherches.

2. Ajouter la relation des deux côtés (voir 4.3), avec `adopter_id` et `adopter` dans `Animal`, et `animals` dans `Adopter`.

3. ⚠️ **Supprime `refuge.db`** : `create_all` n'ajoute pas la nouvelle colonne `adopter_id` à une table existante (voir « migrations », 4.3).

4. Créer `app/routers/adopters.py` sur le modèle des animaux.

**Le cas de l'email en double.** La contrainte `unique` est vérifiée par la **base** au moment du `commit()`. SQLAlchemy lève alors une `IntegrityError`. Sans précaution, cela donne une **erreur 500**. On l'intercepte pour la transformer en 409 :

```python
try:
    session.commit()
except IntegrityError:
    session.rollback()   # la session est dans un état invalide : on annule
    raise HTTPException(status_code=409, detail="Cet email est déjà utilisé")
```

> 💡 Pourquoi ne pas vérifier avant avec un `SELECT` ? Parce que deux requêtes simultanées pourraient passer le `SELECT` en même temps, puis toutes les deux insérer (on appelle ça une *race condition*). La contrainte en base est la **seule garantie fiable** ; le `SELECT` préalable peut servir à donner un message plus tôt, mais ne remplace pas la contrainte.

**Lire avec la relation.** `GET /adopters/{id}` renvoie `AdopterReadWithAnimals`, qui inclut `animals: list[AnimalRead]`. On n'écrit aucune jointure : l'ORM charge `adopter.animals` tout seul. Regarde la console avec `echo=True` : tu verras le second `SELECT` partir.

**Supprimer un adoptant qui a des animaux ?** Il y a plusieurs stratégies :

| Stratégie | Effet |
|---|---|
| **Refuser (409)** | **Notre choix** : le plus sûr |
| Cascade | Supprime aussi les animaux (dangereux ici !) |
| Mettre à `NULL` | Les animaux perdent leur adoptant |

### Étape 7 : L'action métier « adopter »

**Objectif :** une route qui n'est pas du CRUD, avec des règles métier.

```python
@router.post("/{animal_id}/adopt", response_model=AnimalReadWithAdopter)
def adopt_animal(animal_id: int, data: AdoptionRequest, session: Session = Depends(get_session)):
    animal = get_animal_or_404(animal_id, session)
    if animal.status == AnimalStatus.adopte:
        raise HTTPException(status_code=409, detail="Cet animal est déjà adopté")
    adopter = session.get(Adopter, data.adopter_id)
    if not adopter:
        raise HTTPException(status_code=404, detail="Adoptant introuvable")
    animal.adopter = adopter          # l'ORM remplit adopter_id pour moi
    animal.status = AnimalStatus.adopte
    session.commit()
    session.refresh(animal)
    return animal
```

Remarque : `animal.adopter = adopter` suffit. On manipule des **objets**, et l'ORM traduit en `UPDATE animal SET adopter_id = 1, status = 'adopte' WHERE id = 2`.

**Règle bonus** (déjà dans la correction) : si on repasse un animal en « disponible » via `PATCH`, il perd son adoptant (`detach_if_not_adopted`). Sinon, la base deviendrait incohérente.

### Étape 8 : Filtres, recherche, pagination

**Objectif :** des paramètres de query optionnels qui construisent la requête.

```python
@router.get("", response_model=list[AnimalRead])
def list_animals(
    status_filter: AnimalStatus | None = Query(default=None, alias="status"),
    species: Species | None = None,
    search: str | None = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    session: Session = Depends(get_session),
):
    query = select(Animal)
    if status_filter:
        query = query.where(Animal.status == status_filter)
    if species:
        query = query.where(Animal.species == species)
    if search:
        query = query.where(Animal.name.ilike(f"%{search}%"))
    return session.exec(query.order_by(Animal.id).offset(offset).limit(limit)).all()
```

- `alias="status"` : dans l'URL on écrit `?status=...`, mais en Python on nomme la variable `status_filter`, car `status` est déjà le module importé depuis FastAPI.
- `le=100` sur `limit` : on empêche un client de demander un million de lignes d'un coup.
- La requête se construit **par morceaux**, et rien ne part en base avant `session.exec()`.

**Tester :** `/animals?species=chat`, `/animals?status=disponible&search=re`, `/animals?limit=2&offset=2`.

### Étape 9 : Le front (HTML et `fetch`)

**Objectif :** consommer notre API depuis un navigateur.

**Servir le front depuis FastAPI**, dans `main.py` :

```python
from fastapi.staticfiles import StaticFiles
app.mount("/app", StaticFiles(directory="static", html=True), name="static")
```

Le front et l'API sont sur la **même origine** (`localhost:8000`), donc il n'y a pas de problème de CORS (voir 8.2).

**Le cœur du front est `fetch`.** Dans `static/app.js`, tout passe par une petite fonction :

```javascript
async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (response.status === 204) return null;
  const data = await response.json();
  if (!response.ok) throw new Error(`${response.status} — ${data.detail}`);
  return data;
}

// Utilisation :
const animals = await api("/animals?species=chat");                                // GET
await api("/animals", { method: "POST", body: JSON.stringify({ name: "Rex", species: "chien", age: 4 }) });
await api("/animals/3", { method: "PATCH", body: JSON.stringify({ age: 5 }) });
await api("/animals/3", { method: "DELETE" });
```

À comprendre :

- `fetch` renvoie une **Promise**, d'où `async` et `await`.
- ⚠️ `fetch` **ne lève pas d'erreur sur un 404 ou un 500**, seulement sur une panne réseau. Il faut tester `response.ok` (vrai si le code est entre 200 et 299).
- `JSON.stringify` transforme un objet JS en texte JSON, et `response.json()` fait l'inverse.
- On **échappe** tout texte venant de l'API avant de l'insérer dans le HTML (fonction `esc`). Sinon, un animal nommé `<img src=x onerror=alert(1)>` exécuterait du JavaScript : c'est une faille **XSS**.

**Exercice :** ouvre les DevTools (F12), onglet **Réseau** (*Network*), puis crée un animal dans l'interface. Observe la requête `POST`, son corps, le code `201` et la réponse JSON. C'est **exactement** ce qu'on a étudié en partie 2.

### Étape 10 : Les tests automatisés

**Objectif :** prouver que l'API fonctionne, et le re-prouver après chaque modification.

`tests/test_api.py` utilise le `TestClient` de FastAPI, qui simule des requêtes HTTP sans lancer de serveur, et une **base SQLite en mémoire** neuve pour chaque test :

```python
app.dependency_overrides[get_session] = get_test_session
```

C'est la force de l'injection de dépendances : on **remplace** la vraie base par une base de test, sans toucher au code des routes.

Un test suit toujours le schéma **AAA** : *Arrange* (préparer), *Act* (agir), *Assert* (vérifier).

```python
def test_delete_animal(client):
    client.post("/animals", json=REX)                       # Arrange
    response = client.delete("/animals/1")                  # Act
    assert response.status_code == 204                      # Assert
    assert client.get("/animals/1").status_code == 404
```

Lancer : `pytest -v`.

**Exercice :** écris un test qui vérifie que `GET /animals?limit=0` renvoie 422.

### Étape 11 : Git et GitHub

**Objectif :** versionner et publier le projet.

```bash
git init
git add .
git status                 # vérifie : .venv/ et refuge.db ne doivent PAS apparaître
git commit -m "Refuge animalier : API REST FastAPI + SQLModel"
```

Le `.gitignore` exclut `.venv/`, `__pycache__/`, `refuge.db` et `.env`. **On ne versionne jamais** l'environnement virtuel, les fichiers générés, ni les secrets.

Puis, sur GitHub : créer un dépôt vide, et suivre les instructions affichées :

```bash
git remote add origin https://github.com/<ton-compte>/tp_api_rest.git
git branch -M main
git push -u origin main
```

Pour la suite : un commit par étape, avec un message clair (« Ajoute le CRUD des adoptants »). L'historique raconte alors la construction du projet.

---

## 7. Tester une API

| Outil | Pour quoi |
|---|---|
| **Swagger** (`/docs`) | Tester à la main, intégré, zéro installation |
| **Navigateur** | Seulement les `GET` |
| **curl** | En ligne de commande, scriptable |
| **Postman / Insomnia / Bruno** | Collections de requêtes, environnements |
| **Extension REST Client** (VS Code) | Fichiers `.http` versionnables |
| **pytest + TestClient** | Tests automatisés, rejouables à l'infini |

Exemples curl (Git Bash) :

```bash
curl http://localhost:8000/animals
curl "http://localhost:8000/animals?species=chat&status=disponible"
curl -X POST http://localhost:8000/animals -H "Content-Type: application/json" \
     -d '{"name": "Rex", "species": "chien", "age": 4}'
curl -X PATCH http://localhost:8000/animals/1 -H "Content-Type: application/json" -d '{"age": 5}'
curl -X POST http://localhost:8000/animals/1/adopt -H "Content-Type: application/json" -d '{"adopter_id": 1}'
curl -i -X DELETE http://localhost:8000/animals/1     # -i affiche le code et les en-têtes
```

---

## 8. Bonnes pratiques et sécurité

### 8.1 Checklist d'une API propre

- [ ] URL en noms au pluriel, verbes HTTP pour l'action
- [ ] Bons codes de statut (201 à la création, 204 à la suppression, 404, 409, 422)
- [ ] Validation côté serveur de **toutes** les entrées
- [ ] Messages d'erreur clairs, sans détails internes (pas de stack trace envoyée au client)
- [ ] Pagination sur les listes, avec une limite maximale
- [ ] Schémas d'entrée et de sortie distincts (pas d'`id` imposé par le client, pas de champ privé renvoyé)
- [ ] Contraintes d'intégrité en base (unique, clés étrangères), pas seulement dans le code
- [ ] Documentation à jour (gratuite avec FastAPI)
- [ ] Tests automatisés

### 8.2 CORS

Le navigateur bloque par défaut un `fetch` du site `http://localhost:5173` vers l'API `http://localhost:8000`, car l'**origine** est différente (protocole, domaine ou port). C'est la *Same-Origin Policy*. Pour l'autoriser, l'API doit l'accepter explicitement :

```python
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["*"], allow_headers=["*"])
```

Dans notre projet, on n'en a pas besoin : le front est servi par l'API elle-même. ⚠️ Ne jamais mettre `allow_origins=["*"]` en production sur une API avec authentification.

### 8.3 Sécurité : ce qu'on a et ce qui manque

| Menace | Dans le projet |
|---|---|
| Injection SQL | ✅ Protégé par l'ORM (requêtes paramétrées) |
| XSS (front) | ✅ Échappement avec `esc()` avant insertion dans le HTML |
| Données invalides | ✅ Validation Pydantic |
| Abus sur les listes | ✅ `limit` plafonné à 100 |
| **Authentification** | ❌ Absente : n'importe qui peut tout supprimer. Normal pour un TP, inacceptable en production (voir partie 9) |
| HTTPS | ❌ En local seulement. En production, toujours HTTPS |

---

## 9. Pour aller plus loin

Idées d'exercices bonus, du plus simple au plus ambitieux :

1. **Tri** : ajouter `?sort=age` ou `?sort=-arrival_date` à `GET /animals`.
2. **Compteur** : `GET /stats` renvoie le nombre d'animaux par statut (utilise `func.count` et `group_by`).
3. **Total pour la pagination** : renvoyer `{"items": [...], "total": 42}` au lieu d'une simple liste.
4. **Annuler une adoption** : `POST /animals/{id}/return`.
5. **Relation N-N** : une table `Veterinarian` et une table d'association `AnimalVeterinarian` (un animal voit plusieurs vétérinaires, un vétérinaire soigne plusieurs animaux).
6. **Migrations** avec Alembic : ajouter un champ `vaccinated: bool` sans supprimer la base.
7. **Authentification** : un endpoint `POST /token` (OAuth2 avec JWT) ; seuls les bénévoles connectés peuvent créer, modifier ou supprimer.
8. **PostgreSQL** avec Docker : changer seulement `DATABASE_URL`, et constater que tout marche.
9. **Upload de photo** pour chaque animal (`UploadFile`).
10. **Refaire la même API** avec une autre stack (Express + Prisma, ou Symfony + Doctrine) : tu verras que les concepts (ressources, verbes, codes, ORM, relations) sont **identiques**.

---

## 10. Glossaire

| Terme | Définition |
|---|---|
| **API** | Interface qui permet à un programme d'utiliser les services d'un autre |
| **Endpoint** | Couple « méthode + URL » exposé par l'API (ex. `GET /animals`) |
| **Ressource** | Entité manipulée par l'API (un animal, un adoptant) |
| **URI** | Identifiant d'une ressource (`/animals/2`) |
| **REST** | Style d'architecture basé sur les ressources et les verbes HTTP |
| **CRUD** | Create, Read, Update, Delete |
| **JSON** | Format texte d'échange de données |
| **Idempotent** | Le même appel répété donne le même état final |
| **Stateless** | Le serveur ne garde pas d'état de conversation entre deux requêtes |
| **ORM** | Outil qui fait correspondre classes et tables |
| **Session (ORM)** | Espace de travail qui regroupe les modifications avant le `commit` |
| **Transaction** | Ensemble d'opérations validées (commit) ou annulées (rollback) en bloc |
| **PK / FK** | Clé primaire / clé étrangère |
| **Migration** | Script versionné qui fait évoluer le schéma de la base |
| **Lazy loading** | Chargement d'une relation seulement quand on y accède |
| **Sérialisation** | Objet vers texte (JSON) ; la **désérialisation** fait l'inverse |
| **Injection de dépendance** | Le framework fournit à la fonction ce dont elle a besoin (`Depends`) |
| **Swagger / OpenAPI** | Standard de description d'API, et interface de test générée |
| **CORS** | Mécanisme qui autorise un front d'une autre origine à appeler l'API |
| **XSS** | Injection de JavaScript malveillant dans une page |
| **Venv** | Environnement Python isolé, propre au projet |

---

## 11. Quiz de révision

1. Quelle méthode HTTP et quelle URL pour lire l'adoptant n°7 ?
2. Quel code de statut après une création réussie ? Après une suppression ?
3. Différence entre 401 et 403 ?
4. `PATCH /animals/2` avec `{"age": 5}` : que deviennent les autres champs ? Et avec `PUT` ?
5. Pourquoi `GET /deleteAnimal?id=3` est-il une mauvaise idée (au moins 2 raisons) ?
6. À quoi sert `session.commit()` ? Et `session.refresh()` ?
7. Où est la clé étrangère entre `Adopter` et `Animal`, et pourquoi de ce côté ?
8. Pourquoi a-t-on une classe `AnimalCreate` sans `id` ?
9. Que se passerait-il sans le `try/except IntegrityError` sur l'email ?
10. `fetch` lève-t-il une erreur si l'API répond 404 ?
11. Pourquoi revalider côté serveur si le formulaire HTML a déjà `required` ?
12. On ajoute un champ `vaccinated` au modèle, on relance : la colonne apparaît-elle en base ?

<details>
<summary><strong>Corrigé</strong></summary>

1. `GET /adopters/7`.
2. `201 Created` ; `204 No Content`.
3. **401** : on ne sait pas qui tu es (pas ou mal authentifié). **403** : on sait qui tu es, mais tu n'as pas le droit.
4. `PATCH` : ils ne changent pas. `PUT` : la requête est refusée en 422 car il manque des champs obligatoires ; avec tous les obligatoires, les champs optionnels non envoyés reprennent leur valeur par défaut.
5. Le verbe est dans l'URL au lieu de la méthode, et un `GET` doit être **sûr** : un robot d'indexation, un préchargement du navigateur ou un simple lien cliqué pourraient supprimer des données.
6. `commit` envoie toutes les modifications en base dans une transaction. `refresh` relit l'objet depuis la base (pour l'id généré, les valeurs par défaut calculées par la base…).
7. Dans `animal` (`adopter_id`), car c'est le côté **N** : une ligne `animal` ne peut référencer qu'un seul adoptant, alors qu'un adoptant ne pourrait pas stocker une liste dans une seule colonne.
8. L'`id` est généré par la base. Le client ne doit pas pouvoir le choisir (risque d'écraser ou de deviner des données).
9. Une erreur **500** (exception non gérée), au lieu d'un 409 compréhensible, et la session resterait dans un état invalide.
10. **Non.** Il ne rejette la promesse que pour une erreur réseau. Il faut tester `response.ok` ou `response.status`.
11. Parce que n'importe qui peut appeler l'API sans passer par le formulaire (curl, Postman, script). Le front est un confort, le serveur est la sécurité.
12. **Non.** `create_all` ne modifie pas une table existante. Il faut supprimer la base (en TP) ou écrire une migration (Alembic).
</details>

---

*Bon courage pour la semaine. On refait tout ensemble, étape par étape. 🐾*
