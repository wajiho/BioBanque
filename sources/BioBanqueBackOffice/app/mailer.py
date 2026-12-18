from fastapi import UploadFile
from fastapi_mail import ConnectionConfig, FastMail, MessageSchema
from starlette.concurrency import run_in_threadpool
from puremagic import from_stream, PureError
from dotenv import load_dotenv
from os import getenv
from app.model import ContactMail, DemandeMail

load_dotenv()

conf = ConnectionConfig(
    MAIL_USERNAME=getenv("MAIL_USERNAME"),
    MAIL_PASSWORD=getenv("MAIL_PASSWORD"),
    MAIL_FROM=getenv("MAIL_FROM"),
    MAIL_PORT=getenv("MAIL_PORT"),
    MAIL_SERVER=getenv("MAIL_SERVER"),
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True,
)
mailer = FastMail(conf)

MIME_TYPE_LIST = ["image/jpeg", "image/png", "image/webp", "application/pdf"]

MAX_SIZE = 10 * 1024 * 1024  # 10 MiB


def get_body_contact(mail_data: ContactMail):
    return f"Demandeur : {mail_data.nom_prenom}\nAdresse mail : {mail_data.email}\nContenu : {mail_data.message}"


def get_body_demande(mail_data: DemandeMail):
    one = f"Demande de {mail_data.nom_prenom}, établissement : {mail_data.etablissement}, adresse mail : {mail_data.email}, numéro de téléphone : {mail_data.telephone}\n\n"
    two = f"Maladies : {', '.join(mail_data.maladies)}. Types d'échantillons : {', '.join(mail_data.types)}\n"
    three = f"Nombre de patients : {mail_data.nombre_patients}, nombre d'échantillons : {mail_data.nombre_echantillons}, quantité : {mail_data.quantite}\n\n"
    four = f"Projet : {mail_data.projet or "aucune information donnée"}"
    return one + two + three + four


async def maintenance_email(traceback: str):
    message = MessageSchema(
        subject="Erreur Biobanque !",
        recipients=getenv("MAIL_MAINTENANCE").split(","),
        body=traceback,
        subtype="plain",
    )
    await mailer.send_message(message)


async def check_mime(file: UploadFile):
    try:
        # On run from_stream dans un threadpool, car la fonction est synchrone
        mime = await run_in_threadpool(
            from_stream,
            file.file,
            mime=True,
        )
        if mime not in MIME_TYPE_LIST:
            return False
    # Si puremagic n'arrive pas à ouvrir ou déterminer le type
    except PureError:
        return False
    return True
