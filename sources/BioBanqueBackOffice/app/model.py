from fastapi import File, UploadFile
from pydantic import BaseModel, Field
from typing import Annotated
from datetime import date


class CSVCatalogue(BaseModel):
    """
    Modèle du fichier CSV du catalogue
    """

    thematique_nom: str | None
    maladie_libelle: str
    type_echantillon: str
    nb_echantillons: int
    nb_patients_distincts: int


class CSVMaladie(BaseModel):
    """
    Modèle du fichier CSV maladie
    """

    maladie_libelle: str
    informations: str


class MaladieAll(BaseModel):
    """
    Données utilisées dans catalogue
    """

    class MaladieAllData(BaseModel):
        maladie_libelle: str
        thematique_nom: str | None = None
        nb_echantillons: int
        types_echantillons: list[str]

    import_date: date
    maladie_list: list[MaladieAllData]


class Maladie(BaseModel):
    """
    Données utilisées dans la vue Maladie
    """

    class MaladieData(BaseModel):
        type: str
        nb_echantillons: int
        pourcentage: int
        nb_patients_distincts: int

    maladie_libelle: str
    nb_echantillons: int
    data: list[MaladieData]
    informations: str


class ContactMail(BaseModel):
    """
    Données d'entrées nécessaires pour créer un mail de Contact
    """

    nom_prenom: str = Field(max_length=50)
    email: str = Field(max_length=50)
    objet: str = Field(max_length=100)
    message: str = Field(max_length=300)


class DemandeMail(BaseModel):
    """
    Données d'entrées nécessaires pour créer un mail de Demande
    """

    nom_prenom: str = Field(max_length=50)
    etablissement: str = Field(max_length=50)
    email: str = Field(max_length=50)
    telephone: str = Field(max_length=50)
    maladies: list[str] = Field(max_length=20)
    types: list[str] = Field(max_length=20)
    nombre_patients: str = Field(max_length=200)
    nombre_echantillons: str = Field(max_length=200)
    quantite: str = Field(max_length=200)
    projet: str = Field(max_length=2000)  # Correspond un peut près à une page Word
    echeance: date
    files: Annotated[list[UploadFile] | None, File()] = None
