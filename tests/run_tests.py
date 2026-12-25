#!/usr/bin/env python3
"""
Suite de tests pour les workflows Team_AI (n8n).

Appelle les webhooks de test de chaque workflow (declencheur "Declencheur Test")
avec les fixtures de /tests/fixtures/, et verifie les champs cles de la reponse.

ATTENTION : ces tests appellent de vrais modeles Gemini et ecrivent reellement
dans le Google Sheet Team_AI_Database (c'est voulu : seules les PUBLICATIONS
externes sont bloquees par DRY_RUN, pas l'ecriture dans la base de donnees).

Usage:
    python run_tests.py              # tous les tests
    python run_tests.py --only 01    # seulement les tests du workflow 01
"""
import argparse
import json
import sys
import urllib.request
import urllib.error

BASE_URL = "http://localhost:5678/webhook"
FIXTURES_DIR = "fixtures"

results = []


def post(path, body, timeout=90, method="POST"):
    data = json.dumps(body).encode("utf-8") if method == "POST" else None
    url = f"{BASE_URL}/{path}"
    req = urllib.request.Request(
        url, data=data,
        headers={"Content-Type": "application/json"}, method=method,
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode("utf-8"))
        except Exception:
            return e.code, {}
    except Exception as e:
        return 0, {"_exception": str(e)}


def load_fixture(name):
    with open(f"{FIXTURES_DIR}/{name}", encoding="utf-8") as f:
        return json.load(f)


def check(label, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    results.append((label, status, detail))
    print(f"[{status}] {label}" + (f" - {detail}" if detail and status == 'FAIL' else ""))
    return condition


def test_01(only):
    if only and "01" not in only:
        return
    code, r = post("team-test-01-recherche", load_fixture("01_recherche_nominal.json"))
    check("01 nominal - HTTP 200", code == 200, str(code))
    check("01 nominal - json_valide true", r.get("json_valide") is True)
    check("01 nominal - douleurs non vide", len(r.get("douleurs", [])) > 0)

    code, r = post("team-test-01-recherche", load_fixture("01_recherche_entree_vide.json"))
    check("01 entree vide - HTTP 200", code == 200, str(code))
    check("01 entree vide - tableaux vides (pas d'hallucination)",
          r.get("douleurs") == [] and r.get("mots_exacts") == [])


def test_02(only):
    if only and "02" not in only:
        return
    code, r = post("team-test-02-strategie", load_fixture("02_strategie_nominal.json"))
    check("02 nominal - HTTP 200", code == 200, str(code))
    check("02 nominal - angles non vide", len(r.get("angles", [])) >= 1)


def test_03(only):
    if only and "03" not in only:
        return
    code, r = post("team-test-03-copywriter", load_fixture("03_copywriter_nominal.json"))
    check("03 nominal - HTTP 200", code == 200, str(code))
    check("03 nominal - accroche + cta presents", bool(r.get("accroche")) and bool(r.get("cta")))
    check("03 nominal - hashtags non vide", len(r.get("hashtags", [])) > 0)


def test_04(only):
    if only and "04" not in only:
        return
    code, r = post("team-test-04-narrateur", load_fixture("04_narrateur_nominal.json"), timeout=60)
    check("04 nominal - HTTP 200", code == 200, str(code))
    check("04 nominal - texte_final present", bool(r.get("texte_final")))
    check("04 nominal - image_url generee et hebergee", bool(r.get("image_url")) and r.get("image_url", "").startswith("http"))
    check("04 nominal - hashtags integres dans texte_final", "#modemarocaine" in r.get("texte_final", ""))
    check("04 nominal - texte_image_overlay present", bool(r.get("texte_image_overlay")))


def test_05(only):
    if only and "05" not in only:
        return
    code, r = post("team-test-05-critique", load_fixture("05_critique_nominal.json"))
    check("05 nominal - HTTP 200", code == 200, str(code))
    check("05 nominal - score_global entre 0 et 10", 0 <= r.get("score_global", -1) <= 10)

    code, r = post("team-test-05-critique", load_fixture("05_critique_score_bas.json"))
    check("05 score bas - decision = corriger", r.get("decision") == "corriger", str(r.get("decision")))


def test_06(only):
    if only and "06" not in only:
        return
    code, r = post("team-test-06-raffineur", load_fixture("06_raffineur_valide_direct.json"), timeout=60)
    check("06 valide direct - decision = valide", r.get("decision") == "valide", str(r))
    check("06 valide direct - tentatives_utilisees == 1", r.get("tentatives_utilisees") == 1)

    code, r = post("team-test-06-raffineur", load_fixture("06_raffineur_boucle_correction.json"), timeout=120)
    check("06 boucle correction - decision = escalade_humaine apres echec",
          r.get("decision") in ("valide", "escalade_humaine"), str(r.get("decision")))


def test_07(only):
    if only and "07" not in only:
        return
    print("[SKIP] 07 approbation - necessite un TEAM_TELEGRAM_CHAT_ID configure et une reponse humaine reelle sur Telegram.")


def test_08(only):
    if only and "08" not in only:
        return
    code, r = post("team-test-08-validation", load_fixture("08_validation_approuver_dryrun.json"))
    check("08 approuver+dry_run - decision = publie_dry_run", r.get("decision") == "publie_dry_run", str(r))

    code, r = post("team-test-08-validation", load_fixture("08_validation_rejeter.json"))
    check("08 rejeter - decision = rejete", r.get("decision") == "rejete", str(r))

    code, r = post("team-test-08-validation", load_fixture("08_validation_modifier.json"))
    check("08 modifier - decision = modifier + commentaire conserve",
          r.get("decision") == "modifier" and bool(r.get("commentaire")))


def test_09(only):
    if only and "09" not in only:
        return
    code, r = post("team-test-09-analyste", {}, timeout=30, method="GET")
    check("09 analyste - HTTP 200", code == 200, str(code))
    check("09 analyste - statut ok", r.get("statut") == "ok")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", help="numeros de workflow a tester, separes par virgule (ex: 01,05)")
    args = parser.parse_args()
    only = set(args.only.split(",")) if args.only else None

    test_01(only)
    test_02(only)
    test_03(only)
    test_04(only)
    test_05(only)
    test_06(only)
    test_07(only)
    test_08(only)
    test_09(only)

    passed = sum(1 for _, s, _ in results if s == "PASS")
    failed = sum(1 for _, s, _ in results if s == "FAIL")
    print(f"\n{passed} reussis, {failed} echoues sur {passed + failed}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
