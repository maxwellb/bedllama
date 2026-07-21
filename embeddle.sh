#!/usr/bin/bash

D="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="$(uv python find)"
SAVE_QUERYDOCS=1

mkdir -p "$D/.tmp"
mkdir -p "$D/data/querydocs"

MODEL="${OLLAMA_MODEL:-"snowflake-arctic-embed2:568m"}"
MODEL_NAME="$(cut -d: -f1 <<<"${MODEL}")"
MODEL_TAG="$(cut -d: -f2 <<<"${MODEL}")"
if [[ -z "${MODEL_TAG}" ]]; then
    MODEL_TAG="latest"
fi

OLLAMA_HOST="${OLLAMA_HOST:-"http://localhost:11434"}"

# If the first argument looks like a mode, set it; otherwise, default to "query".
MODE="$1"
if [[ "${MODE}" = "query" ]]; then
    shift
elif [[ "${MODE}" = "document" ]]; then
    shift
elif [[ "${MODE}" = "calc" ]]; then
    shift
    $PYTHON "$D/lib/compute_similarity.py" "$@"
    exit $?
else
    MODE="query"
fi

QUERY_INPUT="$1"

# If an argument was passed, assume it is a query literal; otherwise, read from stdin.
QUERYDOC=$(mktemp -p "$D/.tmp" querydoc.XXXXXX)
if [[ -z "${QUERY_INPUT}" ]]; then
    if ! cat > "${QUERYDOC}"; then
        rm -f "${QUERYDOC}"
        exit 1
    fi
else
    echo -n "${QUERY_INPUT}" > "${QUERYDOC}"
    shift
fi

# Reject empty input so we never embed (and hash) a zero-length document/query.
if [[ ! -s "${QUERYDOC}" ]]; then
    echo "embeddle: refusing to embed empty input (upstream produced no data)" >&2
    rm -f "${QUERYDOC}"
    exit 1
fi

# Construct the JSON API payload
API_BODY=$(mktemp -p "$D/.tmp" embed_request.XXXXXX)
jq -n --arg m "${MODEL}" --rawfile q "${QUERYDOC}" '{model: $m, input: [$q]}' > "${API_BODY}"

API_URL="${OLLAMA_HOST}/api/embed"

# Send the request to the Ollama API and process the response
save_embedding() {
    curl -s -X POST "${API_URL}" -H "Content-Type: application/json" -d @"${API_BODY}" \
    | $PYTHON "$D/lib/save_embedding.py" "${MODE}" "${QUERYDOC}" "${MODEL_NAME}" "${MODEL_TAG}"
}
OUT_FILE=$(save_embedding)
DOC_SLUG=$(basename "${OUT_FILE}" | cut -d. -f1)

if [[ -n "${SAVE_QUERYDOCS}" ]]; then
    mv "${QUERYDOC}" "$D/data/querydocs/${DOC_SLUG}"
fi

echo "${OUT_FILE}"

# Cleanup temporary files
rm -f "$D/.tmp/"*
