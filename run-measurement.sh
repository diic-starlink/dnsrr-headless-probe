#!/usr/bin/env sh

ENGINE="podman"

set -eu

for arg in "$@"; do
  case "$arg" in
    --engine=*)
      ENGINE="${arg#--engine=}"
      ;;
    *)
      echo "Unknown argument: $arg" >&2
      exit 1
      ;;
  esac
done

IMAGE_NAME="${IMAGE_NAME:-dns-recommender-measurement}"
MEASUREMENT_URL="${MEASUREMENT_URL:-https://dns.diic-hpi.org}"
MEASUREMENT_TIMEOUT="${MEASUREMENT_TIMEOUT:-900}"
OUTPUT_DIR="${OUTPUT_DIR:-$(pwd)/output}"
CACHE_DIR="${CACHE_DIR:-$(pwd)/cache}"

# Browser selection (empty = random each run, see browsers.py)
BROWSER="${BROWSER:-}"
BROWSER_VERSION="${BROWSER_VERSION:-}"
BROWSER_VERSIONS="${BROWSER_VERSIONS:-10}"
RANDOM_SEED="${RANDOM_SEED:-}"

abs_path() {
  case "$1" in
    /*) printf '%s' "$1" ;;
    *) printf '%s/%s' "$(pwd)" "$1" ;;
  esac
}
OUTPUT_DIR="$(abs_path "${OUTPUT_DIR}")"
CACHE_DIR="$(abs_path "${CACHE_DIR}")"

mkdir -p "${OUTPUT_DIR}" "${CACHE_DIR}"

$ENGINE build --platform=linux/amd64 -t "${IMAGE_NAME}" .

$ENGINE run --rm \
  --platform=linux/amd64 \
  --shm-size=2g \
  --network=bridge \
  -e "MEASUREMENT_URL=${MEASUREMENT_URL}" \
  -e "MEASUREMENT_TIMEOUT=${MEASUREMENT_TIMEOUT}" \
  -e "OUTPUT_DIR=/app/output" \
  -e "BROWSER=${BROWSER}" \
  -e "BROWSER_VERSION=${BROWSER_VERSION}" \
  -e "BROWSER_VERSIONS=${BROWSER_VERSIONS}" \
  -e "RANDOM_SEED=${RANDOM_SEED}" \
  -v "${OUTPUT_DIR}:/app/output:Z" \
  -v "${CACHE_DIR}:/cache:Z" \
  "${IMAGE_NAME}"
