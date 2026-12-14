// L'API est servie par le même serveur, donc j'utilise des URL relatives.
const API = "";

// ---------- Utilitaires ----------

// J'enveloppe fetch : j'envoie du JSON, et je transforme les erreurs HTTP en exceptions lisibles.
async function api(path, options = {}) {
  const response = await fetch(API + path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (response.status === 204) return null; // pas de contenu après un DELETE
  const data = await response.json();
  if (!response.ok) {
    // FastAPI renvoie {detail: "..."} ou, en 422, une liste d'erreurs de validation.
    const detail = Array.isArray(data.detail)
      ? data.detail.map((e) => `${e.loc.at(-1)} : ${e.msg}`).join(", ")
      : data.detail;
    throw new Error(`${response.status} — ${detail}`);
  }
  return data;
}

function showMessage(text, type = "success") {
  const el = document.querySelector("#message");
  el.textContent = text;
  el.className = type;
}

// Je récupère les champs d'un formulaire ; les champs vides deviennent null.
function formToJson(form) {
  const data = Object.fromEntries(new FormData(form));
  delete data.id;
  for (const key in data) if (data[key] === "") data[key] = null;
  return data;
}

// J'échappe le texte avant de l'injecter dans le HTML (protection XSS).
function esc(value) {
  const div = document.createElement("div");
  div.textContent = value ?? "";
  return div.innerHTML;
}

// ---------- Onglets ----------

document.querySelectorAll(".tab").forEach((tab) =>
  tab.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((t) => t.classList.toggle("active", t === tab));
    document.querySelectorAll(".panel").forEach((p) => p.classList.toggle("hidden", p.id !== tab.dataset.tab));
  })
);

// ---------- Animaux ----------

const animalForm = document.querySelector("#animal-form");

async function loadAnimals() {
  // Je passe les filtres en query string : GET /animals?status=...&species=...
  const params = new URLSearchParams();
  const search = document.querySelector("#search").value.trim();
  const status = document.querySelector("#filter-status").value;
  const species = document.querySelector("#filter-species").value;
  if (search) params.set("search", search);
  if (status) params.set("status", status);
  if (species) params.set("species", species);

  const animals = await api(`/animals?${params}`);
  document.querySelector("#animals-body").innerHTML = animals.map((a) => `
    <tr>
      <td>${a.id}</td>
      <td>${esc(a.name)}</td>
      <td>${a.species}</td>
      <td>${esc(a.breed)}</td>
      <td>${a.age} an(s)</td>
      <td><span class="badge ${a.status}">${a.status}</span></td>
      <td class="row-actions">
        <button class="small secondary" onclick="editAnimal(${a.id})">Modifier</button>
        ${a.status !== "adopte" ? `<button class="small" onclick="openAdopt(${a.id})">Adopter</button>` : ""}
        <button class="small danger" onclick="deleteAnimal(${a.id})">Supprimer</button>
      </td>
    </tr>`).join("") || `<tr><td colspan="7">Aucun animal.</td></tr>`;
}

async function editAnimal(id) {
  // Je charge l'animal (GET /animals/{id}) et je pré-remplis le formulaire.
  const animal = await api(`/animals/${id}`);
  for (const [key, value] of Object.entries(animal)) {
    if (animalForm.elements[key]) animalForm.elements[key].value = value ?? "";
  }
  document.querySelector("#animal-form-title").textContent = `Modifier ${animal.name}`;
  animalForm.scrollIntoView({ behavior: "smooth" });
}

function resetAnimalForm() {
  animalForm.reset();
  animalForm.elements.id.value = "";
  document.querySelector("#animal-form-title").textContent = "Ajouter un animal";
}

animalForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const id = animalForm.elements.id.value;
  const data = formToJson(animalForm);
  data.age = Number(data.age);
  if (!data.arrival_date) delete data.arrival_date; // je laisse l'API mettre la date du jour
  try {
    // Pas d'id → je crée (POST) ; sinon je modifie (PATCH).
    if (id) await api(`/animals/${id}`, { method: "PATCH", body: JSON.stringify(data) });
    else await api("/animals", { method: "POST", body: JSON.stringify(data) });
    showMessage(id ? "Animal modifié." : "Animal ajouté.");
    resetAnimalForm();
    loadAnimals();
  } catch (err) {
    showMessage(err.message, "error");
  }
});

async function deleteAnimal(id) {
  if (!confirm("Supprimer cet animal ?")) return;
  try {
    await api(`/animals/${id}`, { method: "DELETE" });
    showMessage("Animal supprimé.");
    loadAnimals();
  } catch (err) {
    showMessage(err.message, "error");
  }
}

document.querySelector("#animal-cancel").addEventListener("click", resetAnimalForm);
document.querySelector("#search").addEventListener("input", loadAnimals);
document.querySelector("#filter-status").addEventListener("change", loadAnimals);
document.querySelector("#filter-species").addEventListener("change", loadAnimals);

// ---------- Adoption ----------

const adoptDialog = document.querySelector("#adopt-dialog");
let adoptAnimalId = null;

async function openAdopt(id) {
  const [animal, adopters] = await Promise.all([api(`/animals/${id}`), api("/adopters")]);
  if (!adopters.length) return showMessage("Créez d'abord un adoptant.", "error");
  adoptAnimalId = id;
  document.querySelector("#adopt-name").textContent = animal.name;
  document.querySelector("#adopt-select").innerHTML = adopters
    .map((a) => `<option value="${a.id}">${esc(a.first_name)} ${esc(a.last_name)}</option>`)
    .join("");
  adoptDialog.showModal();
}

adoptDialog.addEventListener("close", async () => {
  if (adoptDialog.returnValue !== "ok") return;
  const adopterId = Number(document.querySelector("#adopt-select").value);
  try {
    // Action métier : POST /animals/{id}/adopt
    await api(`/animals/${adoptAnimalId}/adopt`, {
      method: "POST",
      body: JSON.stringify({ adopter_id: adopterId }),
    });
    showMessage("Adoption enregistrée 🎉");
    loadAnimals();
  } catch (err) {
    showMessage(err.message, "error");
  }
});

// ---------- Adoptants ----------

const adopterForm = document.querySelector("#adopter-form");

async function loadAdopters() {
  const adopters = await api("/adopters");
  document.querySelector("#adopters-body").innerHTML = adopters.map((a) => `
    <tr>
      <td>${a.id}</td>
      <td>${esc(a.first_name)}</td>
      <td>${esc(a.last_name)}</td>
      <td>${esc(a.email)}</td>
      <td>${esc(a.phone)}</td>
      <td class="row-actions">
        <button class="small secondary" onclick="editAdopter(${a.id})">Modifier</button>
        <button class="small danger" onclick="deleteAdopter(${a.id})">Supprimer</button>
      </td>
    </tr>`).join("") || `<tr><td colspan="6">Aucun adoptant.</td></tr>`;
}

async function editAdopter(id) {
  const adopter = await api(`/adopters/${id}`);
  for (const [key, value] of Object.entries(adopter)) {
    if (adopterForm.elements[key]) adopterForm.elements[key].value = value ?? "";
  }
  document.querySelector("#adopter-form-title").textContent =
    `Modifier ${adopter.first_name} (${adopter.animals.length} animal/animaux adopté(s))`;
}

function resetAdopterForm() {
  adopterForm.reset();
  adopterForm.elements.id.value = "";
  document.querySelector("#adopter-form-title").textContent = "Ajouter un adoptant";
}

adopterForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const id = adopterForm.elements.id.value;
  const data = formToJson(adopterForm);
  try {
    if (id) await api(`/adopters/${id}`, { method: "PATCH", body: JSON.stringify(data) });
    else await api("/adopters", { method: "POST", body: JSON.stringify(data) });
    showMessage(id ? "Adoptant modifié." : "Adoptant ajouté.");
    resetAdopterForm();
    loadAdopters();
  } catch (err) {
    showMessage(err.message, "error");
  }
});

async function deleteAdopter(id) {
  if (!confirm("Supprimer cet adoptant ?")) return;
  try {
    await api(`/adopters/${id}`, { method: "DELETE" });
    showMessage("Adoptant supprimé.");
    loadAdopters();
  } catch (err) {
    showMessage(err.message, "error");
  }
}

document.querySelector("#adopter-cancel").addEventListener("click", resetAdopterForm);

// ---------- Démarrage ----------

loadAnimals();
loadAdopters();
