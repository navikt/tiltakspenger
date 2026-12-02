#!/usr/bin/env bash
# Script for å starte et minimalt docker-compose-oppsett:
#   - postgresSaksbehandling  (port 5433)
#   - postgresMeldekort       (port 5435)
#   - postgresSoknad          (port 5436)
#   - pdfgenrs-service        (port 8084)
#
# Datadelingsbasen og journalposthendelserbasen startes bare når du ber om dem:
#   - postgresDatadeling            (port 5434) med -d
#   - postgresJournalposthendelser  (port 5437) med -j
#
# Nyttig når du kjører appene fra IDE-en og bare trenger databasene og pdfgenrs.
#
# Bruk:
#   ./up-min.sh      for å bare kjøre opp
#   ./up-min.sh -b   for å bygge imagene på nytt og kjøre opp
#   ./up-min.sh -d   for å også starte datadelingsbasen
#   ./up-min.sh -j   for å også starte journalposthendelserbasen
#   ./up-min.sh -h   for hjelp

set -uo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1

tjenester=(
	"postgresSaksbehandling"
	"postgresMeldekort"
	"postgresSoknad"
	"pdfgenrs-service"
)

bygg=false

hjelp() {
	printf "# Bruk: \
\n \
\n./up-min.sh for å bare kjøre opp \
\n-b for å bygge imagene på nytt og kjøre opp \
\n-d for å også starte postgresDatadeling \
\n-j for å også starte postgresJournalposthendelser \
\n \
\nStarter som standard: %s \
\n \
\nTa ned igjen med ./down.sh \
\n *** \
\n" "${tjenester[*]}"
}

while getopts bdjh flag; do
	case "${flag}" in
	b) bygg=true ;;
	d) tjenester+=("postgresDatadeling") ;;
	j) tjenester+=("postgresJournalposthendelser") ;;
	h)
		hjelp
		exit 1
		;;
	*)
		hjelp
		exit 1
		;;
	esac
done

docker_cmd=(docker compose)

# Sjekk om docker-compose finnes; bruk i så fall den
if command -v docker-compose &>/dev/null; then
	echo "Bruker docker-compose"
	docker_cmd=(docker-compose)
fi

opp=(up -d)
if [ "$bygg" = true ]; then
	echo -e "\033[44m*** Bygger imagene på nytt ***\033[0m"
	opp+=(--build)
fi

echo -e "\033[36m*** Starter: ${tjenester[*]} ***\033[0m"
"${docker_cmd[@]}" "${opp[@]}" "${tjenester[@]}"
