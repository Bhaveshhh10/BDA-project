#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DOCKER_CMD="docker"
if ! command -v docker >/dev/null 2>&1 || ! docker info >/dev/null 2>&1; then
    if command -v docker.exe >/dev/null 2>&1; then
        DOCKER_CMD="docker.exe"
    fi
fi

echo "Stopping BDA Hadoop/Hive/Pig cluster..."
cd "$SCRIPT_DIR"
$DOCKER_CMD compose down
