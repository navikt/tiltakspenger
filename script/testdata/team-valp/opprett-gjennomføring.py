#!/usr/bin/env python3
"""Oppretter en gjennomføring i Tiltaksadministrasjon (mulighetsrommet-api) i dev, under en aktiv avtale.

Bruk: se README.md i samme mappe.
"""

import base64
import datetime
import getpass
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
import webbrowser

BASE = "https://mulighetsrommet-api.intern.dev.nav.no/api/tiltaksadministrasjon"
AUD = "dev-gcp:team-mulighetsrommet:mulighetsrommet-api"
# prompt=select_account får Entra til å spørre etter konto i stedet for å gjenbruke innloggingen i nettleseren.
TOKEN_URL = "https://azure-token-generator.intern.dev.nav.no/oauth2/login?prompt=select_account&redirect=" + urllib.parse.quote(
    "/api/obo?aud=" + AUD, safe=""
)

# Delmengde av kometkoderSomGirRett i tiltakspenger-libs (Kometkoder.kt); opplæringstypene krever amoKategorisering/utdanningslop og er ikke med ennå.
STØTTEDE = {
    "ARBEIDSFORBEREDENDE_TRENING",
    "ARBEIDSRETTET_REHABILITERING",
    "AVKLARING",
    "DIGITALT_OPPFOLGINGSTILTAK",
    "JOBBKLUBB",
    "OPPFOLGING",
}


def kall(metode, sti, token, body=None):
    req = urllib.request.Request(
        BASE + sti,
        method=metode,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req) as svar:
            tekst = svar.read().decode()
            return json.loads(tekst) if tekst else None
    except urllib.error.HTTPError as e:
        sys.exit(f"{metode} {sti} ga {e.code}: {e.read().decode(errors='replace')[:500]}")


def hent_token():
    """Åpner tokengeneratoren og gir (token, NAVident) for tokenet som limes inn."""
    print("Velg en Ida-ident med rollene i Tiltaksadministrasjon, og kopier tokenet.", file=sys.stderr)
    webbrowser.open(TOKEN_URL)
    tekst = getpass.getpass("Lim inn tokenet (eller hele JSON-svaret): ").strip()
    token = json.loads(tekst).get("access_token", "") if tekst.startswith("{") else tekst
    try:
        nyttelast = token.split(".")[1]
        claims = json.loads(base64.urlsafe_b64decode(nyttelast + "=" * (-len(nyttelast) % 4)))
    except (IndexError, ValueError):
        sys.exit("Det innlimte er ikke et JWT.")
    if claims.get("exp", 0) < datetime.datetime.now().timestamp():
        sys.exit("Tokenet er utløpt.")
    if not claims.get("NAVident"):
        sys.exit("Tokenet mangler NAVident; bruk OBO-tokenet fra /api/obo.")
    return token, claims["NAVident"]


def main():
    tiltakskode = sys.argv[1] if len(sys.argv) > 1 else "AVKLARING"
    if tiltakskode not in STØTTEDE:
        sys.exit(f"Støttede tiltakskoder: {', '.join(sorted(STØTTEDE))}")

    token, ident = hent_token()

    avtaler = kall("POST", "/avtaler?page=1&size=50", token, {"tiltakstyper": [tiltakskode], "statuser": ["AKTIV"]})["data"]
    avtale = next(
        (
            a
            for a in avtaler
            if a["prismodeller"]
            and any(r["kontorer"] for r in a["kontorstruktur"])
            and a["arrangor"]
            and any(not u["slettet"] for u in a["arrangor"]["underenheter"])
        ),
        None,
    )
    if not avtale:
        sys.exit(f"Fant ingen aktiv avtale for {tiltakskode} med prismodell, kontor og arrangør.")

    region = next(r for r in avtale["kontorstruktur"] if r["kontorer"])
    kontorer = [k["enhetsnummer"] for k in region["kontorer"]]
    arrangør = next(u for u in avtale["arrangor"]["underenheter"] if not u["slettet"])
    start = max(datetime.date.today(), datetime.date.fromisoformat(avtale["startDato"]))
    slutt = start + datetime.timedelta(days=180)
    if avtale["sluttDato"]:
        slutt = min(slutt, datetime.date.fromisoformat(avtale["sluttDato"]))

    id = str(uuid.uuid4())
    kall(
        "PUT",
        "/gjennomforinger",
        token,
        {
            "id": id,
            "avtaleId": avtale["id"],
            "detaljer": {
                "navn": f"Testgjennomføring tiltakspenger {tiltakskode} {start}",
                "startDato": start.isoformat(),
                "sluttDato": slutt.isoformat(),
                "antallPlasser": 50,
                "arrangorId": arrangør["id"],
                "arrangorKontaktpersoner": [],
                "administratorer": [ident],
                # LOPENDE + DIREKTE_VEDTAK godtas av valideringen for alle tiltakstypene i STØTTEDE.
                "oppstart": "LOPENDE",
                "oppmoteSted": None,
                "deltidsprosent": 100.0,
                "tilgjengeligForArrangorDato": None,
                "amoKategorisering": None,
                "prismodellId": avtale["prismodeller"][0]["id"],
                "pameldingType": "DIREKTE_VEDTAK",
                "ansvarligEnhet": kontorer[0],
            },
            "veilederinformasjon": {
                "navRegioner": [region["region"]["enhetsnummer"]],
                "navKontorer": kontorer,
                "navAndreEnheter": [],
                "beskrivelse": None,
                "faneinnhold": None,
                "kontaktpersoner": [],
            },
        },
    )

    gjennomføring = kall("GET", f"/gjennomforinger/{id}", token)
    print(json.dumps(gjennomføring, ensure_ascii=False, indent=2), file=sys.stderr)
    print(f"Opprettet under avtalen {avtale['id']} ({avtale['navn']}), {start}–{slutt}.", file=sys.stderr)
    print(f"gjennomføring\t{id}")


if __name__ == "__main__":
    main()
