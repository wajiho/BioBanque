from fastapi import FastAPI
from pathlib import Path
from shutil import copyfile
from app.startup_functions import (
    load_all_csv,
    function_all_maladie,
    function_maladie_simple,
    seed_csv_files,
)
import pytest


class TestFiles:
    app = FastAPI()
    succes_path = "./tests/files/success"
    fail_path = "./tests/files/fail"

    def test_seed_csv_files_empty_folder(self, monkeypatch, tmp_path):
        monkeypatch.setenv("FILE_PATH", str(tmp_path))
        seed_csv_files()
        assert {f.name for f in tmp_path.iterdir()} == {
            f.name for f in Path("./app/files").glob("*.csv")
        }

    def test_seed_csv_files_keeps_existing_files(self, monkeypatch, tmp_path):
        (tmp_path / "maladie.csv").write_text("existant")
        monkeypatch.setenv("FILE_PATH", str(tmp_path))
        seed_csv_files()
        assert [f.name for f in tmp_path.iterdir()] == ["maladie.csv"]
        assert (tmp_path / "maladie.csv").read_text() == "existant"

    def test_load_all_csv_normal(self, monkeypatch):
        monkeypatch.setenv("FILE_PATH", self.succes_path)
        load_all_csv(self.app)

    @pytest.mark.parametrize(
        "catalogue",
        [
            "catalogue-08-2026.csv",
            "catalogue-2026-09.csv",  # Test sur une colonne manquante
            "catalogue-2026-10.csv",  # Test sur doublons
            "catalogue-juqsh.csv",
            "catalogue.csv",
        ],
    )
    def test_load_all_csv_error(self, monkeypatch, tmp_path, catalogue):
        """
        On teste les fichiers qui déclenchent des erreurs dans un même dossier temporaire.
        """
        source_path = Path(self.fail_path)

        copyfile(
            source_path / catalogue,
            tmp_path / catalogue,
        )

        copyfile(
            source_path / "maladie.csv",
            tmp_path / "maladie.csv",
        )

        monkeypatch.setenv("FILE_PATH", str(tmp_path))

        with pytest.raises(RuntimeError):
            load_all_csv(self.app)

    def test_load_all_csv_multiple_error(self, monkeypatch):
        """
        On vérifie l'erreur si deux fichiers catalogue sont dans le même dossier
        """
        monkeypatch.setenv("FILE_PATH", self.fail_path)

        with pytest.raises(RuntimeError):
            load_all_csv(self.app)

    def test_load_all_csv_doublons_error(self, monkeypatch, tmp_path):
        """
        On vérifie l'erreur si le fichier maladie a des doublons
        """

        copyfile(
            Path(self.succes_path) / "catalogue-2026-08.csv",
            tmp_path / "catalogue-2026-08.csv",
        )

        copyfile(
            Path(self.fail_path) / "maladie-doublons.csv",
            tmp_path / "maladie.csv",
        )

        monkeypatch.setenv("FILE_PATH", str(tmp_path))

        with pytest.raises(RuntimeError):
            load_all_csv(self.app)

    def test_function_all_maladie_normal(self, monkeypatch):
        monkeypatch.setenv("FILE_PATH", self.succes_path)
        load_all_csv(self.app)
        expected = {
            "import_date": "2026-08-01",
            "maladie_list": [
                {
                    "maladie_libelle": "AUTRES POLYNEVRITES INFLAMMATOIRES (PIDC  + DEMYELINISATION CENTRALE)",
                    "thematique_nom": "C06-Neuropathies dysimmunes",
                    "nb_echantillons": 4,
                    "types_echantillons": ["PBMC", "SERUM"],
                },
                {
                    "maladie_libelle": "EPILEPSIE",
                    "thematique_nom": "C02-Epilepsie",
                    "nb_echantillons": 26,
                    "types_echantillons": [
                        "LEUCOCYTES",
                        "PBMC",
                        "SANG TOTAL",
                        "BUFFY COAT",
                        "PLASMA EDTA",
                    ],
                },
            ],
        }
        function_all_maladie(self.app)
        assert self.app.state.res_all_maladie == expected

    def test_function_maladie_simple_normal(self, monkeypatch):
        monkeypatch.setenv("FILE_PATH", self.succes_path)
        load_all_csv(self.app)
        expected = [
            "AUTRES POLYNEVRITES INFLAMMATOIRES (PIDC  + DEMYELINISATION CENTRALE)",
            "EPILEPSIE",
        ]
        function_maladie_simple(self.app)
        assert self.app.state.res_maladie_simple == expected
