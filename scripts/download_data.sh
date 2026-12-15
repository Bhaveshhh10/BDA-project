#!/usr/bin/env bash
set -euo pipefail

# Download & verify Harvard Dataverse Airline On-Time Performance datasets (DOI: 10.7910/DVN/HG7NV7)
# Note: 2008.csv.bz2 contains January-April (months 1-4) only.

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RAW_DIR="$ROOT_DIR/data/raw"
mkdir -p "$RAW_DIR"

# File specifications: filename|dataverse_id|expected_bytes
FILES=(
    "2006.csv.bz2|1374922|115019195"
    "2007.csv.bz2|1374918|121249243"
    "2008.csv.bz2|1374917|39277452"
    "airports.csv|1374930|244438"
    "carriers.csv|1374931|43758"
)

is_html_file() {
    local f="$1"
    head -c 256 "$f" 2>/dev/null | grep -qiE "<!DOCTYPE|<html|<head"
}

validate_file() {
    local f="$1"
    local expected_size="$2"
    if [ ! -f "$f" ] || [ ! -s "$f" ]; then
        return 1
    fi
    if is_html_file "$f"; then
        echo "ERROR: $f appears to be an HTML page instead of dataset content."
        return 1
    fi
    if [[ "$f" == *.bz2 ]]; then
        bzip2 -t "$f" >/dev/null 2>&1 || return 1
    fi
    return 0
}

for entry in "${FILES[@]}"; do
    IFS='|' read -r fname fid expected_size <<< "$entry"
    target="$RAW_DIR/$fname"
    url="https://dataverse.harvard.edu/api/access/datafile/${fid}"

    if validate_file "$target" "$expected_size"; then
        echo "[OK] $fname already exists and passed validation."
        continue
    fi

    echo "[DOWNLOADING] $fname from $url ..."
    tmp_file="${target}.part"
    rm -f "$tmp_file"

    if ! curl -fSL --retry 3 --retry-delay 5 -o "$tmp_file" "$url"; then
        echo "ERROR: Failed to download $fname from $url"
        rm -f "$tmp_file"
        exit 1
    fi

    if is_html_file "$tmp_file"; then
        echo "ERROR: Downloaded HTML error page instead of $fname. Check Harvard Dataverse availability."
        rm -f "$tmp_file"
        exit 1
    fi

    if [[ "$fname" == *.bz2 ]]; then
        echo "[VERIFYING] bzip2 -t $fname ..."
        if ! bzip2 -t "$tmp_file"; then
            echo "ERROR: bzip2 integrity check failed for $fname"
            rm -f "$tmp_file"
            exit 1
        fi
    fi

    mv "$tmp_file" "$target"
    echo "[SUCCESS] $fname downloaded and verified ($(wc -c < "$target") bytes)."
done

echo ""
echo "All 5 datasets in $RAW_DIR are present and verified."
echo "Reminder: 2008.csv.bz2 covers January-April (months 1-4) only."
