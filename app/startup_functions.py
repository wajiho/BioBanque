from fastapi import FastAPI
from pandas import read_csv
from pathlib import Path
from re import fullmatch
from shutil import copyfile
from dotenv import load_dotenv
from os import getenv
from app.model import CSVCatalogue, CSVMaladie
from app.mailer import maintenance_email
from traceback import format_exc


DEFAULT_FILES = Path(__file__).parent / "files"


def seed_csv_files():
    """
    Copie les fichiers CSV du dépôt dans FILE_PATH si ce dossier ne contient aucun CSV
    (premier démarrage sur un volume vide). Les fichiers existants ne sont jamais écrasés.
    """
    load_dotenv()
    FILE_PATH = getenv("FILE_PATH")
    if not FILE_PATH:
        return

    target = Path(FILE_PATH)
    if not target.is_dir() or any(target.glob("*.csv")):
        return

    for source in DEFAULT_FILES.glob("*.csv"):
        copyfile(source, target / source.name)


async def all_startup_functions(app: FastAPI):
    """
    Exécute toutes les fonctions nécéssaires au démarage de l'application.
    load_all_csv doit être exécuté avant function_all_maladie et function_maladie_simple
    """
    try:
        load_all_csv(app)
        function_all_maladie(app)
        function_maladie_simple(app)
    except RuntimeError:
        await maintenance_email(format_exc())
        raise


def load_all_csv(app):
    """
    Charge les deux fichiers CSV en objet Pandas DataFrame en mémoire sur app.state
    """
    try:
        load_dotenv()
        FILE_PATH = getenv("FILE_PATH")

        catalogue_path = list(Path(FILE_PATH).glob("catalogue-*.csv"))

        if len(catalogue_path) != 1:
            raise RuntimeError(
                "ERREUR : Un seul fichier catalogue doit être présent ou le fichier n'a pas été trouvé"
            )

        catalogue_path = catalogue_path[0]

        if not fullmatch(r"catalogue-\d{4}-(0[1-9]|1[0-2])", catalogue_path.stem):
            raise RuntimeError("ERREUR : Le format des dates n'est pas correct")

        # Si le fichier n'est pas trouvé, on garde l'ancien en mémoire
        csv_catalogue = read_csv(catalogue_path, sep=";")
        csv_maladie = read_csv(FILE_PATH + "/maladie.csv", sep=";")

        # On ajoute le premier jour du mois, pour construire un objet date plus tard
        app.state.csv_catalogue_date = catalogue_path.stem.split("-", 1)[1] + "-01"
    except (RuntimeError, FileNotFoundError):
        raise RuntimeError("ERREUR : impossible d'ouvrir les fichiers")

    if not set(CSVCatalogue.model_fields).issubset(csv_catalogue.columns):
        raise RuntimeError(
            "ERREUR : Le fichier Catalogue n'a pas toutes les colonnes obligatoires"
        )
    if not set(CSVMaladie.model_fields).issubset(csv_maladie.columns):
        raise RuntimeError(
            "ERREUR : Le fichier Maladie n'a pas toutes les colonnes obligatoires"
        )

    if not csv_maladie["maladie_libelle"].is_unique:
        raise RuntimeError("ERREUR : Le fichier Maladie a des doublons")

    if csv_catalogue[["type_echantillon", "maladie_libelle"]].duplicated().any():
        raise RuntimeError("ERREUR : Le fichier Catalogue a des doublons")

    # Si on a aucune erreur :
    app.state.csv_catalogue = csv_catalogue
    app.state.csv_maladie = csv_maladie


def function_all_maladie(app: FastAPI):
    """
    Charge le résultat de la requête pour le catalogue (all_maladie)
    """
    df = app.state.csv_catalogue
    # Toujours créer un nouveau DataFrame, pour éviter les effets de bord
    df = df[
        ["thematique_nom", "maladie_libelle", "type_echantillon", "nb_echantillons"]
    ]

    res = df.groupby(["maladie_libelle"], as_index=False).agg(
        thematique_nom=("thematique_nom", "first"),
        nb_echantillons=("nb_echantillons", "sum"),
        types_echantillons=(
            "type_echantillon",
            lambda x: x.dropna().unique().tolist(),  # x est une Series
        ),
    )

    # pour fixer l'erreur avec les données pour l'instant
    res = res.astype(object).where(res.notna(), None)

    app.state.res_all_maladie = {
        "import_date": app.state.csv_catalogue_date,
        "maladie_list": res.to_dict(orient="records"),
    }


def function_maladie_simple(app: FastAPI):
    """
    Charge le résultat de la requête pour la liste des maladies (maladie_simple)
    """
    df = app.state.csv_catalogue

    app.state.res_maladie_simple = sorted(
        df["maladie_libelle"].dropna().unique().tolist()
    )
