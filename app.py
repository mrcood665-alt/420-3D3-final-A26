# ============================================================
# app.py — Frontend Flask
# GameZone Inc. — visualisation des ventes
# ============================================================
# Hiérarchie construite avec le patron Composite; le registre est Singleton.
# ============================================================
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template
from magasin import (
    Employe,
    Succursale,
    Region,
    Compagnie,
    RegistreVentes,
)

app = Flask(__name__)


# ── Données : ventes ───────────────────────────────────────
registre_ventes = RegistreVentes()
registre_ventes.enregistrer("Alice",  59.99, "Jeux vidéo")
registre_ventes.enregistrer("Alice",  24.50, "Cartes à collectionner")
registre_ventes.enregistrer("Alice", 119.00, "Jeux vidéo")
registre_ventes.enregistrer("Bob",    89.99, "Jeux vidéo")
registre_ventes.enregistrer("Bob",    34.25, "Jeux de société")
registre_ventes.enregistrer("Carol",  44.00, "Jeux de société")
registre_ventes.enregistrer("Carol",  12.75, "Cartes à collectionner")
registre_ventes.enregistrer("David",  79.99, "Jeux vidéo")
registre_ventes.enregistrer("David",  19.99, "Cartes à collectionner")
registre_ventes.enregistrer("Emma",   64.50, "Jeux de société")
registre_ventes.enregistrer("Emma",   29.99, "Jeux vidéo")
registre_ventes.enregistrer("Félix",  15.00, "Cartes à collectionner")


# ── Données : hiérarchie ───────────────────────────────────
montreal = Succursale("Montréal-Centre")
montreal.ajouter(Employe("Alice"))
montreal.ajouter(Employe("Bob"))

laval = Succursale("Laval")
laval.ajouter(Employe("Carol"))

quebec_ville = Succursale("Québec-Ville")
quebec_ville.ajouter(Employe("David"))

ottawa = Succursale("Ottawa")
ottawa.ajouter(Employe("Emma"))
ottawa.ajouter(Employe("Félix"))

region_quebec = Region("Québec")
region_quebec.ajouter(montreal)
region_quebec.ajouter(laval)
region_quebec.ajouter(quebec_ville)

region_ontario = Region("Ontario")
region_ontario.ajouter(ottawa)

compagnie = Compagnie("GameZone Inc.")
compagnie.ajouter(region_quebec)
compagnie.ajouter(region_ontario)


# ── Helpers ────────────────────────────────────────────────

def _argent(valeur: float) -> str:
    return f"{valeur:,.2f} $".replace(",", " ")


def _vers_dict(composant, niveau=0):
    icones = {Employe: "👤", Succursale: "🏬", Region: "🗺️", Compagnie: "🏢"}
    node = {
        "nom":          composant.nom,
        "icone":        icones.get(type(composant), "•"),
        "niveau":       niveau,
        "ventes":       _argent(composant.ventes_totales()),
        "transactions": composant.nombre_transactions(),
        "enfants":      [],
    }
    # Les composites exposent leurs enfants dans _enfants pour construire l'arbre.
    for e in getattr(composant, "_enfants", []):
        node["enfants"].append(_vers_dict(e, niveau + 1))
    return node


# ── Route ──────────────────────────────────────────────────

@app.route("/")
def index():
    categories = [
        {"nom": nom, "total": _argent(total)}
        for nom, total in sorted(registre_ventes.total_par_categorie().items())
    ]
    return render_template(
        "index.html",
        arbre=_vers_dict(compagnie),
        total=_argent(compagnie.ventes_totales()),
        nb_transactions=compagnie.nombre_transactions(),
        categories=categories,
        nb_historique=len(registre_ventes.historique()),
    )


if __name__ == "__main__":
    app.run(debug=True)
