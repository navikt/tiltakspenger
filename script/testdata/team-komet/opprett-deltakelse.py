#!/usr/bin/env python3
"""Melder en bruker på en gjennomføring hos Komet i dev og setter start- og sluttdato, med cookien fra amt-deltaker-flate.

Bruk: se README.md i samme mappe.
"""

import datetime
import getpass
import json
import re
import sys
import urllib.error
import urllib.request

# Proxyen for PR-forhåndsvisning i amt-deltaker-flate sender kallet videre til amt-deltaker-bff med OBO-token for innlogget veileder.
BASE = "https://amt-deltaker-flate.intern.dev.nav.no/pr-0/amt-deltaker-bff"
COOKIE = "io.nais.wonderwall.session"
BRUK = "Bruk: opprett-deltakelse.py <gjennomføring-id> <fnr> [startdato] [sluttdato] [enhet]"


def kall(metode, sti, cookie, enhet, body):
    forespørsel = urllib.request.Request(
        BASE + sti,
        method=metode,
        data=json.dumps(body).encode(),
        headers={
            "Cookie": f"{COOKIE}={cookie}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "aktiv-enhet": enhet,
        },
    )
    try:
        with urllib.request.urlopen(forespørsel) as svar:
            innhold = svar.read()
            return json.loads(innhold) if innhold else None
    except urllib.error.HTTPError as feil:
        if feil.code in (302, 401):
            sys.exit("Sesjonen er utløpt eller ugyldig; logg inn på nytt og kopier cookien.")
        tekst = re.sub(r"\d{11}", "[skjult]", feil.read().decode(errors="replace")[:500])
        sys.exit(f"{metode} {sti} svarte {feil.code}: {tekst}")


def les_cookie():
    tekst = getpass.getpass(f"Lim inn verdien av {COOKIE} eller hele Cookie-headeren fra amt-deltaker-flate.intern.dev.nav.no: ").strip()
    for del_ in tekst.split(";"):
        navn, lik, verdi = del_.strip().partition("=")
        if lik and navn == COOKIE:
            return verdi
    return tekst


def main():
    if not 3 <= len(sys.argv) <= 6:
        sys.exit(BRUK)
    gjennomføring_id, fnr = sys.argv[1], sys.argv[2]
    if not re.fullmatch(r"\d\d[4-9]\d{8}", fnr):
        sys.exit("Fnr er ikke syntetisk (tredje siffer 4–9).")
    startdato = datetime.date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else datetime.date.today()
    enhet = sys.argv[5] if len(sys.argv) > 5 else "0420"

    cookie = les_cookie()

    kladd = kall("POST", "/kladd", cookie, enhet, {"deltakerlisteId": gjennomføring_id, "personident": fnr})
    deltaker_id = kladd["deltakerId"]
    if len(sys.argv) > 4:
        sluttdato = sys.argv[4]
    else:
        # Komet avviser sluttdato etter gjennomføringens slutt og etter startdato + maxVarighet (millisekunder i kladden).
        grenser = [datetime.date.fromisoformat(d) for d in [kladd["deltakerliste"]["sluttdato"]] if d]
        if kladd.get("maxVarighet"):
            grenser.append(startdato + datetime.timedelta(days=kladd["maxVarighet"] // 86_400_000))
        if not grenser:
            sys.exit("Gjennomføringen har ingen sluttdato; oppgi sluttdato.")
        sluttdato = min(grenser).isoformat()
    # «annet» krever fritekst, så første annet innhold velges.
    innhold = (kladd.get("deltakelsesinnhold") or {}).get("innhold") or []
    valgt = next((i for i in innhold if i["innholdskode"] != "annet"), None)

    kall(
        "POST",
        f"/pamelding/{deltaker_id}/utenGodkjenning",
        cookie,
        enhet,
        {
            "innhold": [{"innholdskode": valgt["innholdskode"], "beskrivelse": None}] if valgt else [],
            "bakgrunnsinformasjon": "Testdata for tiltakspenger",
            "deltakelsesprosent": None,
            "dagerPerUke": None,
        },
    )

    # Startdato i dag eller tidligere gir status DELTAR.
    deltaker = kall(
        "POST",
        f"/deltaker/{deltaker_id}/startdato",
        cookie,
        enhet,
        {"startdato": startdato.isoformat(), "sluttdato": sluttdato, "begrunnelse": "Testdata for tiltakspenger", "pavirkerPris": False},
    )
    print(f"deltaker\t{deltaker_id}")
    print(f"status\t{deltaker['status']['type']}")
    print(f"periode\t{deltaker['startdato']}–{deltaker['sluttdato']}")


if __name__ == "__main__":
    main()
