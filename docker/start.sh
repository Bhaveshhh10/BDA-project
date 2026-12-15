#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DOCKER_CMD="docker"
if ! command -v docker >/dev/null 2>&1 || ! docker info >/dev/null 2>&1; then
    if command -v docker.exe >/dev/null 2>&1; then
        DOCKER_CMD="docker.exe"
    fi
fi

echo "Starting BDA Hadoop/Hive/Pig cluster using $DOCKER_CMD..."
cd "$SCRIPT_DIR"
$DOCKER_CMD compose up -d --build

echo "Waiting for NameNode (http://localhost:9870) and ResourceManager (http://localhost:8088)..."
for i in $(seq 1 30); do
    if $DOCKER_CMD exec bda-namenode curl -sf http://localhost:9870 >/dev/null 2>&1 && \
       $DOCKER_CMD exec bda-resourcemanager curl -sf http://localhost:8088/ws/v1/cluster/info >/dev/null 2>&1; then
        echo "Hadoop cluster is UP!"
        break
    fi
    sleep 3
done

$DOCKER_CMD compose ps
