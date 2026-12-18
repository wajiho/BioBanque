from fastapi import APIRouter, HTTPException, Request, File
from fastapi_mail import MessageSchema
from typing import Annotated, List
from dotenv import load_dotenv
from os import getenv
from app.model import MaladieAll, Maladie, ContactMail, DemandeMail
from app.mailer import (
    mailer,
    get_body_contact,
    get_body_demande,
    MIME_TYPE_LIST,
    MAX_SIZE,
    check_mime,
)

load_dotenv()

main_router = APIRouter(prefix="")


# Données utilisées dans vue globale
@main_router.get("/maladie", response_model=MaladieAll)
async def all_maladie(request: Request):
    return request.app.state.res_all_maladie


# Données pour une maladie
# On ajoute path ici pour les maladie_libelles qui ont un /
@main_router.get("/maladie/{maladie_libelle:path}", response_model=Maladie)
async def get_maladie(maladie_libelle, request: Request):
    df_catalogue = request.app.state.csv_catalogue
    df_maladie = request.app.state.csv_maladie

    def genere_data(df):
        total = df["nb_echantillons"].sum()

        res = [
            {
                "type": row["type_echantillon"],
                "nb_echantillons": row["nb_echantillons"],
                "pourcentage": round(row["nb_echantillons"] / total * 100),
                "nb_patients_distincts": row["nb_patients_distincts"],
            }
            for _, row in df.iterrows()
        ]
        # Tri par ordre décroissant
        return sorted(res, key=lambda x: x["nb_echantillons"], reverse=True)

    df_catalogue = df_catalogue.loc[
        df_catalogue["maladie_libelle"] == maladie_libelle,
        [
            "maladie_libelle",
            "type_echantillon",
            "nb_echantillons",
            "nb_patients_distincts",
        ],
    ]

    df_maladie = df_maladie[df_maladie["maladie_libelle"] == maladie_libelle]

    if df_maladie["informations"].empty:
        informations = ""
    else:
        informations = df_maladie["informations"].iloc[0]

    return {
        "maladie_libelle": maladie_libelle,
        "nb_echantillons": df_catalogue["nb_echantillons"].sum(),
        "data": genere_data(df_catalogue),
        "informations": informations,
    }


@main_router.get("/maladie_simple", response_model=List[str])
async def maladie_simple(request: Request):
    return request.app.state.res_maladie_simple


@main_router.post("/contact", status_code=201)
async def contact(data: ContactMail):
    message = MessageSchema(
        subject=data.objet,
        recipients=getenv("MAIL_RECIPIENTS").split(","),
        body=get_body_contact(data),
        subtype="plain",
    )
    await mailer.send_message(message)
    return True


@main_router.post(
    "/demande",
    status_code=201,
    responses={400: {"description": "Erreur avec les pièces jointes"}},
)
async def demande(
    data: Annotated[DemandeMail, File()],
):
    if data.files:
        # Check nombre de fichiers
        if len(data.files) > 10:
            raise HTTPException(
                400, "Vous pouvez uniquement envoyer maximum 10 fichiers"
            )
        for f in data.files:
            # Check MIME type de l'en-tête de la requète
            if f.content_type not in MIME_TYPE_LIST:
                raise HTTPException(
                    400, f"L'extension {f.content_type} n'est pas implémenté"
                )
            # Check taille du fichier
            if f.size > MAX_SIZE:
                raise HTTPException(400, f"Le fichier {f.filename} est trop grand")
            # Check MIME type du fichier
            if not await check_mime(f):
                raise HTTPException(
                    400, f"L'extension {f.content_type} n'est pas implémenté"
                )

    message = MessageSchema(
        subject="Demande d'échantillons",
        recipients=getenv("MAIL_RECIPIENTS").split(","),
        body=get_body_demande(data),
        subtype="plain",
        attachments=data.files or [],
    )
    await mailer.send_message(message)
    return True
