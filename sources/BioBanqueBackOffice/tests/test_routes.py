from fastapi.testclient import TestClient
from app.main import app as main_app
import pytest
from httpx2 import Response
from unittest.mock import AsyncMock
from pathlib import Path


@pytest.fixture
def client(monkeypatch):
    async def fake_maintenance_email(*args, **kwargs):
        """
        Dummy fonction pour désactiver l'envoi de mail de maintenance si une erreur est déclenchée
        """
        pass

    monkeypatch.setenv("FILE_PATH", "./tests/files/success")
    for e in [
        "MAIL_USERNAME",
        "MAIL_PASSWORD",
        "MAIL_FROM",
        "MAIL_PORT",
        "MAIL_SERVER",
    ]:
        monkeypatch.setenv(e, "")
    # Supprimer l'envoi de mail en test
    monkeypatch.setattr("app.mailer.maintenance_email", fake_maintenance_email)

    with TestClient(main_app) as client:
        yield client


class TestRoutes:
    base_demande = [
        ("nom_prenom", (None, "Test nom_prenom")),
        ("etablissement", (None, "Test etablissement")),
        ("email", (None, "Test email")),
        ("telephone", (None, "Test telephone")),
        ("maladies", (None, "EPILEPSIE")),
        ("maladies", (None, "GRIPPE A")),
        ("types", (None, "BUFFY COAT")),
        ("nombre_patients", (None, "5")),
        ("nombre_echantillons", (None, "10")),
        ("quantite", (None, "1mL par échantillon")),
        ("projet", (None, "Test projet")),
        ("echeance", (None, "2027-01-01")),
    ]

    def test_get_maladie_normal(self, client):

        response: Response = client.get("/maladie/EPILEPSIE")
        expected = {
            "maladie_libelle": "EPILEPSIE",
            "nb_echantillons": 26,
            "data": [
                {
                    "type": "PLASMA EDTA",
                    "nb_echantillons": 15,
                    "pourcentage": 58,
                    "nb_patients_distincts": 4,
                },
                {
                    "type": "LEUCOCYTES",
                    "nb_echantillons": 7,
                    "pourcentage": 27,
                    "nb_patients_distincts": 4,
                },
                {
                    "type": "SANG TOTAL",
                    "nb_echantillons": 2,
                    "pourcentage": 8,
                    "nb_patients_distincts": 2,
                },
                {
                    "type": "PBMC",
                    "nb_echantillons": 1,
                    "pourcentage": 4,
                    "nb_patients_distincts": 1,
                },
                {
                    "type": "BUFFY COAT",
                    "nb_echantillons": 1,
                    "pourcentage": 4,
                    "nb_patients_distincts": 1,
                },
            ],
            "informations": "lorem",
        }

        assert response.status_code == 200
        assert response.json() == expected

    def test_all_maladie_normal(self, client):
        response: Response = client.get("/maladie")
        assert response.status_code == 200

    def test_maladie_simple_normal(self, client):
        response: Response = client.get("/maladie_simple")
        assert response.status_code == 200

    def test_contact_normal(self, client, monkeypatch):
        # On modifie la valeur du mailer instancié pour avoir un MockMailer
        mock_send_message = AsyncMock()
        monkeypatch.setattr(
            "app.router.mailer.send_message",
            mock_send_message,
        )
        response = client.post(
            "/contact",
            json={
                "nom_prenom": "Test nom_prenom",
                "email": "Test email",
                "objet": "Test objet",
                "message": "Test message",
            },
        )

        assert response.status_code == 201

        mock_send_message.assert_awaited_once()
        message = mock_send_message.await_args.args[0]

        assert message.subject == "Test objet"

    def test_demande_normal(self, client, monkeypatch):
        mock_send_message = AsyncMock()
        monkeypatch.setattr(
            "app.router.mailer.send_message",
            mock_send_message,
        )
        file_pdf = Path("tests/files/attachments/hcl.pdf").read_bytes()
        file_png = Path("tests/files/attachments/hcl.png").read_bytes()
        body = self.base_demande.copy()
        body.append(("files", ("document.pdf", file_pdf, "application/pdf")))
        body.append(("files", ("image.png", file_png, "image/png")))

        response = client.post("/demande", files=body)

        assert response.status_code == 201
        mock_send_message.assert_awaited_once()
        message = mock_send_message.await_args.args[0]

        assert "Test projet" in message.body
        assert "EPILEPSIE" in message.body

    def test_demande_error_mime(self, client, monkeypatch):
        """
        Test avec un fichier dont l'extension n'est pas autorisé
        """
        mock_send_message = AsyncMock()
        monkeypatch.setattr(
            "app.router.mailer.send_message",
            mock_send_message,
        )
        file = Path("tests/files/success/maladie.csv").read_bytes()
        body = self.base_demande.copy()
        body.append(("files", ("document.pdf", file, "application/pdf")))
        response = client.post("/demande", files=body)
        assert response.status_code == 400

    def test_demande_error_file_limit(self, client, monkeypatch):
        """
        Test avec 11 fichiers pour dépasser la limite de 10
        """
        mock_send_message = AsyncMock()
        monkeypatch.setattr(
            "app.router.mailer.send_message",
            mock_send_message,
        )
        file = Path("tests/files/attachments/hcl.pdf").read_bytes()
        body = self.base_demande.copy()
        for _ in range(11):
            body.append(("files", ("document.pdf", file, "application/pdf")))

        response = client.post("/demande", files=body)
        assert response.status_code == 400
