# ============================================================
# magasin.py
# Système de gestion des ventes — GameZone Inc.
# ============================================================
# Ce code a été écrit par un stagiaire. Il fonctionne, mais il
# est difficile à maintenir et à étendre.
# Votre travail : le réusiner en appliquant les patrons appris.
# ============================================================
from abc import ABC, abstractmethod

# ============================================================
# Registre des ventes
# ============================================================

class RegistreVentes:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        if getattr(self, "_initialise", False):
            return
        self._ventes = []
        self._initialise = True # truc pour eviter renitialisation

    def enregistrer(self, employe_nom: str, montant: float, categorie: str) -> None:
        self._ventes.append({
            "employe": employe_nom,
            "montant": montant,
            "categorie": categorie,
        })

    def total_par_categorie(self) -> dict[str, float]:
        totaux: dict[str, float] = {}
        for vente in self._ventes:
            categorie = vente["categorie"]
            totaux[categorie] = totaux.get(categorie, 0.0) + vente["montant"]
        return totaux

    def historique(self) -> list[dict]:
        return [vente.copy() for vente in self._ventes]

    def ventes_par_employe(self, employe_nom: str) -> float:
        return sum(
            vente["montant"] for vente in self._ventes
            if vente["employe"] == employe_nom
        )

    def transactions_par_employe(self, employe_nom: str) -> int:
        return sum(1 for vente in self._ventes if vente["employe"] == employe_nom)


class ComposantVentes(ABC):

    def __init__(self, nom: str):
        self._nom = nom

    @property
    def nom(self) -> str:
        return self._nom

    @abstractmethod
    def ventes_totales(self) -> float:
        pass
    @abstractmethod
    def nombre_transactions(self) -> int:
        pass
    def afficher(self, indent: int = 0) -> None:
        prefix = "  " * indent
        print(
            f"{prefix}{self._icone} {self._nom} — "
            f"{self.ventes_totales():.2f} $ ({self.nombre_transactions()} transactions)"
        )

    def ajouter(self, composant: "ComposantVentes") -> None:
        raise TypeError(
            f"{type(self).__name__} ne peut pas contenir un composant "
            f"de type {type(composant).__name__}"
        )



class Employe(ComposantVentes):
    _icone = "👤"

    def __init__(self, nom: str):
        super().__init__(nom)

    def ventes_totales(self) -> float:
        return RegistreVentes().ventes_par_employe(self._nom)

    def nombre_transactions(self) -> int:
        return RegistreVentes().transactions_par_employe(self._nom)


# ============================================================
# Composite : succursale, région et compagnie
# ============================================================

class CompositeVentes(ComposantVentes):
    _icone = "•"

    def __init__(self, nom: str):
        super().__init__(nom)
        self._enfants: list[ComposantVentes] = []

    def ajouter(self, composant: ComposantVentes) -> None:
        if composant is self:
            raise ValueError("Un composant ne peut pas se contenir lui-même")
        self._enfants.append(composant)

    def retirer(self, composant: ComposantVentes) -> None:
        self._enfants.remove(composant)

    def ventes_totales(self) -> float:
        return sum(enfant.ventes_totales() for enfant in self._enfants)

    def nombre_transactions(self) -> int:
        return sum(enfant.nombre_transactions() for enfant in self._enfants)

    def afficher(self, indent: int = 0) -> None:
        prefix = "  " * indent
        print(f"{prefix}{self._icone} {self._titre} : {self._nom} — {self.ventes_totales():.2f} $ ({self.nombre_transactions()} transactions)")
        for enfant in self._enfants:
            enfant.afficher(indent + 1)


class Succursale(CompositeVentes):
    _icone = "🏬"
    _titre = "Succursale"


class Region(CompositeVentes):
    _icone = "🗺️"
    _titre = "Région"


class Compagnie(CompositeVentes):
    _icone = "🏢"
    _titre = "Compagnie"


# ============================================================
# Programme principal — pour tester
# ============================================================

if __name__ == "__main__":
    # Ventes
    RegistreVentes().enregistrer("Alice", 59.99, "Jeux vidéo")
    RegistreVentes().enregistrer("Alice", 24.50, "Cartes à collectionner")
    RegistreVentes().enregistrer("Bob",   89.99, "Jeux vidéo")
    RegistreVentes().enregistrer("Carol", 44.00, "Jeux de société")
    RegistreVentes().enregistrer("Carol", 12.75, "Cartes à collectionner")

    # Création directe des feuilles Composite.
    alice = Employe("Alice")
    bob = Employe("Bob")
    carol = Employe("Carol")

    # Succursales
    montreal = Succursale("Montréal-Centre")
    montreal.ajouter(alice)
    montreal.ajouter(bob)

    laval = Succursale("Laval")
    laval.ajouter(carol)

    # Région et compagnie (composite)
    quebec = Region("Québec")
    quebec.ajouter(montreal)
    quebec.ajouter(laval)

    gamezone = Compagnie("GameZone Inc.")
    gamezone.ajouter(quebec)

    # Affichage
    gamezone.afficher()
    print()
    print(f"Ventes totales : {gamezone.ventes_totales():.2f} $")
    print(f"Nombre de transactions : {gamezone.nombre_transactions()}")
    print(f"Totaux par catégorie : {RegistreVentes().total_par_categorie()}")
