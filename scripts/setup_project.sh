#!/usr/bin/env bash
set -euo pipefail

# First-time onboarding setup script for BDA Airline Delay Analysis (P6)
# Safe to re-run: preserves existing Docker volumes and valid datasets.

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

DOCKER_CMD="docker"
if ! command -v docker >/dev/null 2>&1 || ! docker info >/dev/null 2>&1; then
    if command -v docker.exe >/dev/null 2>&1 && docker.exe info >/dev/null 2>&1; then
        DOCKER_CMD="docker.exe"
    else
        echo "ERROR: Docker is not running or not installed. Start Docker Desktop and retry."
        exit 1
    fi
fi

echo "[1/5] Checking prerequisites..."
for cmd in curl bzip2 git; do
    if ! command -v "$cmd" >/dev/null 2>&1; then
        echo "ERROR: Required command '$cmd' not found. Please install it first."
        exit 1
    fi
done
echo "  -> Using Docker command: $DOCKER_CMD"

echo "[2/5] Preparing project directories..."
mkdir -p "$ROOT_DIR"/{data/raw,data/sample,data/processed,data/reference,logs,results/mapreduce,results/pig,results/hive,results/charts,results/benchmarks,evidence/hdfs,evidence/mapreduce,evidence/pig,evidence/hive,evidence/visualizations}

echo "[3/5] Downloading and verifying datasets (if missing)..."
chmod +x "$ROOT_DIR/scripts/download_data.sh" "$ROOT_DIR/run_all.sh" "$ROOT_DIR/docker/start.sh" "$ROOT_DIR/docker/stop.sh"
"$ROOT_DIR/scripts/download_data.sh"

echo "[4/5] Building and starting Docker Big Data cluster..."
cd "$ROOT_DIR/docker"
$DOCKER_CMD compose up -d --build

echo "[5/5] Waiting for NameNode and ResourceManager health..."
for i in $(seq 1 30); do
    if $DOCKER_CMD exec bda-namenode curl -sf http://localhost:9870 >/dev/null 2>&1 && \
       $DOCKER_CMD exec bda-resourcemanager curl -sf http://localhost:8088/ws/v1/cluster/info >/dev/null 2>&1; then
        echo "  -> Hadoop cluster is HEALTHY!"
        break
    fi
    sleep 3
done

$DOCKER_CMD compose ps

echo ""
echo "Setup complete! Next steps:"
echo "  1. Run the full pipeline: ./run_all.sh"
echo "  2. Or run stages individually (see README.md)."
echo "  3. Access Web UIs:"
echo "     - HDFS NameNode:         http://localhost:9870"
echo "     - YARN ResourceManager:  http://localhost:8088"
echo "     - MapReduce JobHistory:  http://localhost:19888"
echo "     - HiveServer2 UI:        http://localhost:10002"
