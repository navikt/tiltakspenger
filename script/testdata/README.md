# Testdata hos andre team

Skriptene gir en syntetisk person en deltakelse med status DELTAR på et tiltak som gir rett til tiltakspenger, slik at personen kan søke.
De bruker bare Python 3 fra standardbiblioteket, ber om token eller cookie uten å vise dem, og lagrer dem ikke.
Fnr må være syntetisk (tredje siffer 4–9).

## Rekkefølgen

1. Gjennomføring hos Team Valp: [`team-valp/opprett-gjennomføring.py`](team-valp/README.md) skriver gjennomføring-ID-en.
2. § 14 a-vedtak i Dolly: [`team-dolly/opprett-14a-vedtak.py <fnr>`](team-dolly/README.md) skriver bestillings-ID og status.
3. Påmelding hos Team Komet: [`team-komet/opprett-deltakelse.py <gjennomføring-id> <fnr>`](team-komet/README.md) skriver deltaker-ID og status, som skal være DELTAR.
4. Søknad: [`send-soknad-dev.sh <fnr>`](https://github.com/navikt/tiltakspenger-saksbehandling-api/blob/main/scripts/testdata/send-soknad-dev.sh) i `tiltakspenger-saksbehandling-api/scripts/testdata/` sender en digital søknad som brukeren og venter til den er kommet fram til sb-api.

Søknaden kan også sendes rett til soknad-api uten saksbehandlertoken, med TokenX-token fra `https://tokenx-token-generator.intern.dev.nav.no/api/public/obo` (`aud=dev-gcp:tpts:tiltakspenger-soknad-api`, `pid=<fnr>`).
Deltakelsen vises i `GET /tiltak` i soknad-api med en gang den har status DELTAR.

Team Tiltak har ingen skript ennå, se [`team-tiltak/`](team-tiltak/README.md).
