# Testdata hos Team Valp

Team Valp eier Tiltaksadministrasjon (`mulighetsrommet-api` i `navikt/mulighetsrommet`), der avtaler og gjennomføringer for arbeidsmarkedstiltak opprettes.
En gjennomføring er tiltaket brukeren meldes på; deltakelsen opprettes etterpå hos Team Komet.

## Opprett en gjennomføring

`opprett-gjennomføring.py` oppretter en gjennomføring i dev under den første aktive avtalen for tiltakstypen.
Skriptet skriver gjennomføringen slik API-et returnerer den til stderr, og `gjennomføring<TAB><id>` til stdout.
Gjennomføringen får løpende oppstart, direkte vedtak, 50 plasser og varighet på 180 dager, eller til avtalen slutter.

```bash
script/testdata/team-valp/opprett-gjennomføring.py [tiltakskode]
```

Skriptet åpner tokengeneratoren i nettleseren; velg en `trygdeetaten.no`-ident fra Ida, kopier tokenet og lim det inn når skriptet spør.
Tokenet vises ikke og lagres ikke.

Uten argument brukes `AVKLARING`.
Skriptet støtter tiltakstypene `ARBEIDSFORBEREDENDE_TRENING`, `ARBEIDSRETTET_REHABILITERING`, `AVKLARING`, `DIGITALT_OPPFOLGINGSTILTAK`, `JOBBKLUBB` og `OPPFOLGING`, som alle gir rett til tiltakspenger.
Opplæringstypene krever AMO-kategorisering og er ikke med.
Hvilke tiltakskoder som gir rett, står i `kometkoderSomGirRett` i [`Kometkoder.kt`](https://github.com/navikt/tiltakspenger-libs/blob/main/tiltaksdeltakelse/tiltaksdeltakelse-infrastruktur/src/main/kotlin/tiltaksdeltakelse/infra/http/tiltakshistorikk/komet/Kometkoder.kt) i `tiltakspenger-libs`; Valp og Komet bruker de samme kodene.

## Flyten

Alle kallene går mot `https://mulighetsrommet-api.intern.dev.nav.no/api/tiltaksadministrasjon` med OBO-tokenet som `Authorization: Bearer`.

1. OBO-tokenet hentes fra `https://azure-token-generator.intern.dev.nav.no/api/obo?aud=dev-gcp:team-mulighetsrommet:mulighetsrommet-api`; `NAVident` i tokenet blir administrator for gjennomføringen.
2. `POST /avtaler?page=1&size=50` med `{"tiltakstyper": ["AVKLARING"], "statuser": ["AKTIV"]}` henter aktive avtaler.
   Skriptet velger den første avtalen som har prismodell, en region med kontorer og en arrangør med en underenhet som ikke er slettet.
3. `PUT /gjennomforinger` oppretter gjennomføringen med en ny UUID som `id` og svarer 200 uten innhold:

    ```json
    {
      "id": "<ny UUID>",
      "avtaleId": "<avtalens id>",
      "detaljer": {
        "navn": "Testgjennomføring tiltakspenger AVKLARING <startdato>",
        "startDato": "<senere av i dag og avtalens startdato>",
        "sluttDato": "<startdato + 180 dager, høyst avtalens sluttdato>",
        "antallPlasser": 50,
        "arrangorId": "<underenhetens id>",
        "arrangorKontaktpersoner": [],
        "administratorer": ["<NAVident>"],
        "oppstart": "LOPENDE",
        "oppmoteSted": null,
        "deltidsprosent": 100.0,
        "tilgjengeligForArrangorDato": null,
        "amoKategorisering": null,
        "prismodellId": "<avtalens første prismodell>",
        "pameldingType": "DIREKTE_VEDTAK",
        "ansvarligEnhet": "<regionens første kontor>"
      },
      "veilederinformasjon": {
        "navRegioner": ["<regionens enhetsnummer>"],
        "navKontorer": ["<regionens kontorer>"],
        "navAndreEnheter": [],
        "beskrivelse": null,
        "faneinnhold": null,
        "kontaktpersoner": []
      }
    }
    ```

4. `GET /gjennomforinger/{id}` leser gjennomføringen tilbake, og skriptet skriver svaret ut.

Gjennomføringen er åpen for påmelding, men ikke publisert for veiledere.

## Tilgang

Skriving krever et OBO-token for en ansatt med rollene `TILTAKADMINISTRASJON_GENERELL` og `TILTAKSGJENNOMFORINGER_SKRIV`.
Rollene kommer fra Entra-gruppene i `mulighetsrommet-api/server/src/main/kotlin/no/nav/mulighetsrommet/api/ApplicationConfigDev.kt`, blant annet `0000-CA-Tiltaksadministrasjon_gjennomforing-skriv`.
M2M-tokenet fra `/api/public/m2m` får bare rollen `tiltaksgjennomforing-read` og slipper ikke inn under `/api/tiltaksadministrasjon`.

API-dokumentasjonen ligger på `https://mulighetsrommet-api.intern.dev.nav.no/api/tiltaksadministrasjon/openapi.yaml`.
