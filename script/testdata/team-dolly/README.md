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

Dolly slipper ikke inn `azure-token-generator`, så skriptet bruker en innlogget økt.

1. Logg inn på <https://dolly.ekstern.dev.nav.no>.
2. Kopier hele Cookie-headeren fra en forespørsel i nettleserens utviklerverktøy; den må ha med `io.nais.wonderwall.session` og `__Host-SESSION`.
3. Lim den inn når skriptet spør.

Skriptet viser ikke cookien og lagrer den ikke.

## Flyten

1. `GET /session/csrf` gir CSRF-tokenet i svaret.
   Setter Dolly en ny `__Host-SESSION` i `Set-Cookie`, erstatter den den gamle, siden tokenet bare gjelder i sesjonen det ble laget i.
2. `PUT /dolly-backend/api/v1/ident/<fnr>/leggtilpaaperson` med `X-CSRF-TOKEN` og `{"environments": [], "oppfoelgingsvedtak14a": {"innsatsgruppe": "TRENGER_VEILEDNING", "hovedmal": "SKAFFE_ARBEID", "oppfolgingsEnhet": "0420"}}` lager bestillingen.
3. `GET /dolly-backend/api/v1/bestilling/<id>` hvert femte sekund til `ferdig` er sann.
