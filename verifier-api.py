##############################################################
########################### Bloc 1 ###########################
##############################################################
import re
from getpass import getpass

import httpx

URL_LOCALE = "http://127.0.0.1:8000"
VERSION_ATTENDUE = "credit-v1"
DOSSIER = {
    "dossier_id": "DEMO-001",
    "revenu_mensuel_eur": 2400,
    "mensualite_eur": 600,
    "retards_recents": 1,
}

##############################################################
########################### Bloc 2 ###########################
# ##############################################################
# 1. Reprenez l’appel `client.post()` de l’étape 8 avec `json=DOSSIER` et
#    `headers={"Authorization": f"Bearer {jeton}"}`. Vérifiez le statut
#    avant de lire l’identifiant, le score et la version dans `.json()`.
# 2. Faites deux autres appels en ne changeant qu’un élément à la fois.
#    Pour le revenu nul, créez une copie avec
#    `{**DOSSIER, "revenu_mensuel_eur": 0}`.
# 3. Affichez une ligne par résultat. Renvoyez `all([…])` avec les quatre
#    booléens calculés. Tant que vous laissez `return False`, ce script
#    indique volontairement que la vérification est incomplète.
def verifier(client: httpx.Client, jeton: str, version: str) -> bool:
    # Avant les appels, remplacez chaque None par le statut que vous prévoyez.
    attendus: dict[str, int | None] = {
        "Dossier valide": 200,
        "Jeton absent": 401,
        "Revenu nul": 422,
    }

    sante = client.get("/health")
    ok_sante = (
        sante.status_code == 200
        and sante.json().get("status") == "ok"
        and sante.json().get("version_modele") == version
    )
    print("Santé", sante.status_code, "OK" if ok_sante else "ÉCHEC")

    # À vous : ajoutez les trois POST, puis examinez leurs réponses.
    # Remplacez ce retour provisoire par le bilan de vos quatre contrôles.
    if ok_sante:
    # Changer un seul élément de la requête de référence à la fois.
        dossier_invalide = {**DOSSIER, "revenu_mensuel_eur": 0}
        essais = {
            "Dossier valide": client.post(
                "/predict", json=DOSSIER, headers=entetes
            ),
            "Jeton absent": client.post("/predict", json=DOSSIER),
            "Revenu nul": client.post("/predict", json=dossier_invalide, headers=entetes),
        }

        for nom, reponse in essais.items():
            print(f"{nom:16} attendu : {attendus[nom]}  reçu : {reponse.status_code}")

        prediction = essais["Dossier valide"]

        
        prediction = essais["Dossier valide"]
        if prediction.status_code == 200:
            try:
                corps = prediction.json()
                ecart = abs(corps["score_demo"] - score_reference)
                print(
                    "Score API et version :", corps["score_demo"], corps["version_modele"]
                )
                print("Écart avec scikit-learn :", ecart)
            except (ValueError, KeyError, TypeError):
                print(
                    "HTTP 200 reçu. Vérifiez le JSON de /predict : il faut un score_demo numérique et une version_modele."
                )

        erreur_donnees = essais["Revenu nul"]
        if erreur_donnees.status_code == 422:
            # FastAPI indique dans loc le champ du dossier dont la valeur est refusée.
            try:
                champ_rejete = erreur_donnees.json()["detail"][0]["loc"]
                print("Champ rejeté :", " → ".join(map(str, champ_rejete)))
            except (ValueError, KeyError, TypeError, IndexError):
                print(
                    "Le revenu a été rejeté. Examinez le corps de la réponse 422 pour localiser le champ."
                )
    else:
        print("Commencez par obtenir un JSON valide à GET /health.")

        return False
##############################################################
########################### Bloc 3 ###########################
##############################################################
def main() -> int:
    adresse = input(f"URL du service [Entrée = {URL_LOCALE}] : ").strip().rstrip("/")
    adresse = adresse or URL_LOCALE
    local = adresse == URL_LOCALE
    # L’adresse attendue est celle du tableau de bord, sans chemin ni identifiants.
    if not local and not re.fullmatch(r"https://[a-z0-9-]+\.onrender\.com", adresse):
        print(
            "Copiez l'URL HTTPS de votre service onrender.com, sans /docs ni /health."
        )
        return 1
    # Le jeton de démonstration local figure dans .env.example.
    jeton = (
        "mlw-tp01-local"
        if local
        else getpass("Jeton de votre service Render : ").strip()
    )
    if not jeton:
        print("Saisissez le jeton configuré dans Render.")
        return 1
    try:
        # Le premier appel peut attendre le réveil d'une instance Render Free.
        with httpx.Client(base_url=adresse, timeout=90, trust_env=not local) as client:
            succes = verifier(client, jeton, VERSION_ATTENDUE)
    except httpx.RequestError as erreur:
        print(
            f"ÉCHEC | Connexion ({type(erreur).__name__}). Vérifiez l'URL et le service."
        )
        return 1
    return 0 if succes else 1


if __name__ == "__main__":
    raise SystemExit(main())

## structure_output: restreindre les réponses du llm pour pouvoir vérifier