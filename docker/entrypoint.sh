#!/bin/sh
# Entry point of the AI Dungeon Master image: starts Ollama inside the
# container, makes sure the model is in the models volume, then runs the
# command.
#
#   dm create --wiki /data/wikis/my-wiki --name my-world   Creator mode (prints a WORLD ID)
#   dm create --new --name my-game                         no wiki: a quick generated world
#   dm play --world <world id>                             a new session in that world
#   dm play --resume last                                  continue the latest session
#   dm sessions                                            list worlds and sessions
#   dm eval ...  /  dm probe <name>                        the eval harness / a probe
#   dm shell                                               a shell in the container
set -e

cmd="${1:-help}"
[ $# -gt 0 ] && shift

if [ "$cmd" = "help" ] || [ "$cmd" = "--help" ] || [ "$cmd" = "-h" ]; then
    sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'
    exit 0
fi
if [ "$cmd" = "shell" ]; then
    exec /bin/bash "$@"
fi

mkdir -p "${ADM_DATA_DIR:-/data}" "${OLLAMA_MODELS:-/models}"

# Ollama, in the background (its log goes to the data volume).
ollama serve > "${ADM_DATA_DIR:-/data}/ollama.log" 2>&1 &
tries=0
until ollama list > /dev/null 2>&1; do
    tries=$((tries + 1))
    if [ "$tries" -gt 60 ]; then
        echo "Ollama did not start; see ${ADM_DATA_DIR:-/data}/ollama.log" >&2
        exit 1
    fi
    sleep 0.5
done
if ! ollama show "$ADM_MODEL" > /dev/null 2>&1; then
    echo "[first run: downloading $ADM_MODEL into the models volume (~6 GB, only once)]"
    ollama pull "$ADM_MODEL"
fi

case "$cmd" in
    create)   exec python create_session.py "$@" ;;
    play)     exec python play.py "$@" ;;
    sessions) exec python play.py --sessions "$@" ;;
    eval)     exec python evals/run_eval.py "$@" ;;
    probe)    name="$1"; shift; exec python "evals/probe_${name}.py" "$@" ;;
    smoke)    exec python smoke_test.py "$@" ;;
    *)        echo "unknown command: $cmd (try: dm help)" >&2; exit 2 ;;
esac
