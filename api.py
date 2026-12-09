"""Point de départ. Construisez votre API en suivant le TP 01."""

import hmac
import json
import os
from math import exp
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(title="Mon API de crédit fictive", version="1.0.0")

chemin = Path("modele-credit.json")
modele_credit = json.loads(chemin.read_text(encoding="utf-8"))

# Jeton attendu : variable d'environnement TP01_API_TOKEN
API_TOKEN = os.environ.get("TP01_API_TOKEN", "")

# Sécurité : HTTPBearer(auto_error=False) pour renvoyer notre propre 401
bearer_scheme = HTTPBearer(auto_error=False)


def verifier_jeton(
    identifiants: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> None:
    """Valide le jeton Bearer ; renvoie 401 si absent ou invalide."""
    if identifiants is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Jeton manquant",
            headers={"WWW-Authenticate": "Bearer"},
        )
    # comparaison à temps constant sur les octets encodés
    if not hmac.compare_digest(
        identifiants.credentials.encode("utf-8"),
        API_TOKEN.encode("utf-8"),
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Jeton invalide",
            headers={"WWW-Authenticate": "Bearer"},
        )


class Dossier(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    dossier_id: str = Field(pattern=r"^DEMO-\d{3}$")
    revenu_mensuel_eur: int = Field(gt=0, le=1_000_000)
    mensualite_eur: int = Field(ge=0, le=1_000_000)
    retards_recents: int = Field(ge=0, le=12)


class Prediction(BaseModel):
    dossier_id: str
    score_demo: float
    version_modele: str


@app.get("/health")
async def health():
    if not API_TOKEN:
        # 503 : défaut de configuration visible pour le monitoring
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Configuration incomplète : TP01_API_TOKEN absente",
        )
    return {
        "status": "ok",
        "version_modele": modele_credit.get("version_modele", "inconnue"),
    }


@app.post("/predict", dependencies=[Depends(verifier_jeton)])
async def predict(dossier: Dossier) -> Prediction:
    taux_effort = dossier.mensualite_eur / dossier.revenu_mensuel_eur
    logit = (
        modele_credit["intercept"]
        + taux_effort * modele_credit["coefficients"]["part_du_revenu"]
        + dossier.retards_recents * modele_credit["coefficients"]["retards_recents"]
    )
    score = 100 / (1 + exp(-logit))

    return Prediction(
        dossier_id=dossier.dossier_id,
        score_demo=score,
        version_modele=modele_credit.get("version_modele", "inconnue"),
    )