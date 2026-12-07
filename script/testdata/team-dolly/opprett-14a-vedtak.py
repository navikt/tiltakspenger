#!/usr/bin/env python3
"""Gir en syntetisk person et § 14 a-vedtak gjennom Dolly-fasade-proxyen i dev, med M2M-token fra azure-token-generator.

Bruk: se README.md i samme mappe.
"""

import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HOST = "https://testnav-dolly-fasade-proxy.intern.dev.nav.no"
API = HOST + "/api/v1/dolly"
TOKEN_URL = "https://azure-token-generator.intern.dev.nav.no/api/public/m2m"
AUD = "dev-gcp:dolly:testnav-dolly-fasade-proxy"
BRUK = "Bruk: opprett-14a-vedtak.py <fnr> [innsatsgruppe, standard TRENGER_VEILEDNING] [oppfølgingsenhet, standard 0420]"


def hent_token():
    data = urllib.parse.urlencode({"aud": AUD}).encode()
    req = urllib.request.Request(TOKEN_URL, method="POST", data=data)
    with urllib.request.urlopen(req) as svar:
        return svar.read().decode().strip()


def kall(metode, url, token, body=None):
    headere = {"Authorization": f"Bearer {token}", "Accept": "application/json", "Content-Type": "application/json"}
    forespørsel = urllib.request.Request(url, method=metode, headers=headere, data=None if body is None else json.dumps(body).encode())
    try:
        with urllib.request.urlopen(forespørsel) as svar:
            return json.loads(svar.read() or b"null")
    except urllib.error.HTTPError as feil:
        tekst = re.sub(r"\d{11}", "[skjult]", feil.read().decode(errors="replace")[:500])
        sys.exit(f"{metode} {url} svarte {feil.code}: {tekst}")


def main():
    if not 2 <= len(sys.argv) <= 4:
        sys.exit(BRUK)
    fnr = sys.argv[1]
    if not re.fullmatch(r"\d\d[4-9]\d{8}", fnr):
        sys.exit("Fnr er ikke syntetisk (tredje siffer 4–9).")
    innsatsgruppe = sys.argv[2] if len(sys.argv) > 2 else "TRENGER_VEILEDNING"
    enhet = sys.argv[3] if len(sys.argv) > 3 else "0420"

    token = hent_token()
    bestilling_id = kall(
        "PUT",
        f"{API}/leggtilendre/ident/{fnr}",
        token,
        {"environments": [], "oppfoelgingsvedtak14a": {"innsatsgruppe": innsatsgruppe, "hovedmal": "SKAFFE_ARBEID", "oppfolgingsEnhet": enhet}},
    )
    print(f"bestilling\t{bestilling_id}")

    # ponytail: fast avstand og tak på 5 minutter; Dolly-bestillinger for ett vedtak tar sekunder.
    bestilling = {}
    for _ in range(60):
        bestilling = kall("GET", f"{API}/bestilling/{bestilling_id}", token)
        if bestilling.get("ferdig"):
            break
        time.sleep(5)
    else:
        sys.exit("Bestillingen er ikke ferdig etter 5 minutter.")
    status = json.dumps(bestilling.get("status") or [], ensure_ascii=False)
    print(f"status\t{re.sub(r'[0-9]{11}', '[skjult]', status)}")
    if bestilling.get("feil"):
        sys.exit(f"Bestillingen feilet: {bestilling['feil']}")


if __name__ == "__main__":
    main()
