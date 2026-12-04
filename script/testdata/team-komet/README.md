# Testdata hos Team Komet

Team Komet eier deltakelsene på gjennomføringene fra Team Valp (`navikt/amt-deltakelser` og `navikt/amt-stottetjenester`).
Tiltakspenger leser deltakelsene herfra gjennom `tiltakspenger-tiltak`.

## Meld på en bruker

```bash
script/testdata/team-komet/opprett-deltakelse.py <gjennomføring-id> <fnr> [startdato] [sluttdato] [enhet]
```

Gjennomføringen lages med [`../team-valp/opprett-gjennomføring.py`](../team-valp/opprett-gjennomføring.py), og brukeren trenger et § 14 a-vedtak fra [`../team-dolly/opprett-14a-vedtak.py`](../team-dolly/opprett-14a-vedtak.py).
Fnr må være syntetisk (tredje siffer 4–9); andre avvises før noe sendes.
Komet godtar trolig bare én deltakelse per bruker og gjennomføring.
Startdato er i dag som standard, og sluttdato er det tidligste av gjennomføringens sluttdato og startdato pluss tiltakets maksvarighet (17 uker for avklaring).
Startdato i dag eller tidligere gir status DELTAR med en gang, og en sluttdato utover noen av de to grensene gir 400.
Enheten sendes som `aktiv-enhet` og er `0420` som standard.
Skriptet ber om cookien uten å vise den, og lagrer den ikke.
Til slutt skriver det deltaker-ID, status og periode.

## Tilgang

`amt-deltaker-bff` slipper ikke inn `azure-token-generator`, så skriptet bruker en innlogget økt i stedet.

1. Logg inn på <https://amt-deltaker-flate.intern.dev.nav.no> med en Ida-ident som har veiledertilgang til brukeren.
2. Kopier verdien av cookien `io.nais.wonderwall.session` eller hele Cookie-headeren fra nettleserens utviklerverktøy.
3. Lim den inn når skriptet spør.

Skrivetilgangen sjekkes i `poao-tilgang`, som krever Modia-gruppa for oppfølging og godkjenning fra tilgangsmaskinen.
Tilgangsmaskinen har åpne endepunkter i dev, så du kan sjekke en ident mot en bruker før du kjører skriptet:

```bash
curl -s -H "API-Version: 2" https://tilgangsmaskin.intern.dev.nav.no/dev/regel/komplett/<Ida-ident>/<fnr>
curl -s https://tilgangsmaskin.intern.dev.nav.no/dev/ansatt/<Ida-ident>
```

Det første kallet svarer `{"beskyttelsesbehov":["INTET"]}` når identen har tilgang, og en avvisning med årsak når den ikke har det.
Det andre viser identens grupper for enhet, geografi og adressebeskyttelse, men ikke Modia-gruppene.

Kallene går gjennom proxyen `/pr-:id/amt-deltaker-bff` i `amt-deltaker-flate`, som bytter økten til et OBO-token for `amt-deltaker-bff`.

## Innsatsgruppe

Komet avviser kladden med «Bruker har ikke riktig innsatsgruppe» når brukerens § 14 a-vedtak ikke har en innsatsgruppe tiltakstypen tillater.
Avklaring krever situasjonsbestemt, spesielt tilpasset, gradert varig eller varig tilpasset innsats.
Gi brukeren et § 14 a-vedtak i Dolly: søk opp identen, velg «Legg til/endre», og bestill oppfølgingsvedtak § 14 a med innsatsgruppen «Trenger veiledning» (situasjonsbestemt innsats).
Det samme kallet går mot `PUT /dolly-backend/api/v1/ident/<fnr>/leggtilpaaperson` med `{"environments": [], "oppfoelgingsvedtak14a": {"innsatsgruppe": "TRENGER_VEILEDNING", "hovedmal": "SKAFFE_ARBEID", "oppfolgingsEnhet": "0420"}}` og Dolly-sesjonen fra nettleseren.
[`../team-dolly/opprett-14a-vedtak.py`](../team-dolly/opprett-14a-vedtak.py) gjør dette kallet.
Sett oppfølgingsenheten til den samme enheten som skriptet bruker, standard 0420.
Dolly fatter vedtaket gjennom testendepunktet i `veilarbvedtaksstotte`, som krever en rolle maskintokenet fra token-generatoren ikke har.

## Flyten

1. `POST /kladd` med `{"deltakerlisteId": "<gjennomføring-id>", "personident": "<fnr>"}` lager en kladd og gir `deltakerId` og tiltakets innholdselementer.
2. `POST /pamelding/<deltakerId>/utenGodkjenning` melder på uten å dele utkast med brukeren.
   Body: `{"innhold": [{"innholdskode": "<første kode som ikke er annet>", "beskrivelse": null}], "bakgrunnsinformasjon": "Testdata for tiltakspenger", "deltakelsesprosent": null, "dagerPerUke": null}`.
3. `POST /deltaker/<deltakerId>/startdato` med `{"startdato": "<ÅÅÅÅ-MM-DD>", "sluttdato": "<ÅÅÅÅ-MM-DD>", "begrunnelse": "Testdata for tiltakspenger", "pavirkerPris": false}` setter perioden og svarer med deltakelsen.
   Uten dette blir deltakeren stående i VENTER_PA_OPPSTART.

Alle kallene har headerne `aktiv-enhet`, `Content-Type: application/json` og `Accept: application/json`.
Kontraktene ligger i `amt-deltaker-bff/src/main/kotlin/no/nav/amt/deltaker/bff/veileder/api/` i `navikt/amt-deltakelser`.
