# Testdata hos Dolly

Dolly (`navikt/testnorge`) lager syntetiske testpersoner og legger opplysninger på dem i dev.
§ 14 a-vedtaket eies av team obo i `veilarbvedtaksstotte`, men Dolly fatter det gjennom et testendepunkt der, så skriptet går mot Dolly.

## Fatt et § 14 a-vedtak

```bash
script/testdata/team-dolly/opprett-14a-vedtak.py <fnr> [innsatsgruppe] [oppfølgingsenhet]
```

Komet krever et § 14 a-vedtak med riktig innsatsgruppe før brukeren kan meldes på, se [`../team-komet/README.md`](../team-komet/README.md#innsatsgruppe).
Innsatsgruppen er `TRENGER_VEILEDNING` (situasjonsbestemt innsats) som standard, hovedmålet er alltid `SKAFFE_ARBEID`, og oppfølgingsenheten er `0420`.
Fnr må være syntetisk (tredje siffer 4–9); andre avvises før noe sendes.
Skriptet følger bestillingen til den er ferdig, og skriver bestillings-ID og status.

## Tilgang

Skriptet henter et M2M-token fra `azure-token-generator` med `aud=dev-gcp:dolly:testnav-dolly-fasade-proxy`, så det krever ingen innlogging eller cookie, bare at `naisdevice` er tilkoblet.

## Flyten

1. `POST https://azure-token-generator.intern.dev.nav.no/api/public/m2m` med `aud=dev-gcp:dolly:testnav-dolly-fasade-proxy` gir et bærer-token.
2. `PUT https://testnav-dolly-fasade-proxy.intern.dev.nav.no/api/v1/dolly/leggtilendre/ident/<fnr>` med `{"environments": [], "oppfoelgingsvedtak14a": {"innsatsgruppe": "TRENGER_VEILEDNING", "hovedmal": "SKAFFE_ARBEID", "oppfolgingsEnhet": "0420"}}` returnerer bestillings-ID-en.
3. `GET https://testnav-dolly-fasade-proxy.intern.dev.nav.no/api/v1/dolly/bestilling/<id>` hvert femte sekund til `ferdig` er sann.
