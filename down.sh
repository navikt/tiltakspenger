#!/usr/bin/env bash
# Stopper alle tjenestene i docker-compose og rydder containere fra tjenester som er fjernet.
# Bruk:
#   ./down.sh      for å stoppe
#   ./down.sh -v   for å også slette de lokale databasene (volumene)

set -uo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1

ned=(down --remove-orphans)
case "${1:-}" in
"") ;;
-v) ned+=(--volumes) ;;
*)
	echo "Bruk: ./down.sh [-v]   (-v sletter også de lokale databasene)"
	exit 1
	;;
esac

docker compose "${ned[@]}"
