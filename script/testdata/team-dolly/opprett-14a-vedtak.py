#!/usr/bin/env python3
"""Gir en syntetisk person et § 14 a-vedtak gjennom Dolly i dev, med Cookie-headeren fra en innlogget Dolly-økt.

Bruk: se README.md i samme mappe.
"""

import getpass
import json
import re
import sys
import time
import urllib.error
import urllib.request

HOST = "https://dolly.ekstern.dev.nav.no"
API = HOST + "/dolly-backend/api/v1"
BRUK = "Bruk: opprett-14a-vedtak.py <fnr> [innsatsgruppe, standard TRENGER_VEILEDNING] [oppfølgingsenhet, standard 0420]"


class IngenOmdirigering(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


ÅPNER = urllib.request.build_opener(IngenOmdirigering)


def kall(metode, url, cookie, csrf=None, body=None):
    headere = {"Cookie": cookie, "Accept": "application/json", "Content-Type": "application/json"}
    if csrf:
        headere["X-CSRF-TOKEN"] = csrf
    forespørsel = urllib.request.Request(url, method=metode, headers=headere, data=None if body is None else json.dumps(body).encode())
    try:
        with ÅPNER.open(forespørsel) as svar:
            return json.loads(svar.read() or b"null"), svar.headers
    except urllib.error.HTTPError as feil:
        if feil.code in (302, 401):
            sys.exit("Dolly-økten er utløpt; logg inn på nytt og kopier Cookie-headeren.")
        if feil.headers.get("x-dolly-csrf") == "invalid":
            sys.exit("Dolly avviste CSRF-tokenet; Cookie-headeren må ha med __Host-SESSION.")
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

    cookie = getpass.getpass("Lim inn hele Cookie-headeren fra dolly.ekstern.dev.nav.no: ").strip()
    if "io.nais.wonderwall.session=" not in cookie or "__Host-SESSION=" not in cookie:
        sys.exit("Cookie-headeren må ha med både io.nais.wonderwall.session og __Host-SESSION.")

    # CSRF-tokenet gjelder bare i sesjonen det ble laget i, så en ny __Host-SESSION fra svaret erstatter den gamle.
    svar, headere = kall("GET", HOST + "/session/csrf", cookie)
    for set_cookie in headere.get_all("Set-Cookie") or []:
        ny = re.match(r"__Host-SESSION=([^;]+)", set_cookie)
        if ny:
            cookie = re.sub(r"__Host-SESSION=[^;]+", "__Host-SESSION=" + ny.group(1), cookie)

    bestilling, _ = kall(
        "PUT",
        f"{API}/ident/{fnr}/leggtilpaaperson",
        cookie,
        svar["token"],
        {"environments": [], "oppfoelgingsvedtak14a": {"innsatsgruppe": innsatsgruppe, "hovedmal": "SKAFFE_ARBEID", "oppfolgingsEnhet": enhet}},
    )
    print(f"bestilling\t{bestilling['id']}")

    # ponytail: fast avstand og tak på 5 minutter; Dolly-bestillinger for ett vedtak tar sekunder.
    for _ in range(60):
        if bestilling.get("ferdig"):
            break
        time.sleep(5)
        bestilling, _ = kall("GET", f"{API}/bestilling/{bestilling['id']}", cookie)
    else:
        sys.exit("Bestillingen er ikke ferdig etter 5 minutter.")
    status = json.dumps(bestilling.get("status") or [], ensure_ascii=False)
    print(f"status\t{re.sub(r'[0-9]{11}', '[skjult]', status)}")
    if bestilling.get("feil"):
        sys.exit(f"Bestillingen feilet: {bestilling['feil']}")


if __name__ == "__main__":
    main()
