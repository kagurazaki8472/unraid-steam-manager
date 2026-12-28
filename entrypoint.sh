#!/bin/bash
set -e

mkdir -p /serverdata/servers

echo "Starting LinuxGSM Web GUI on port 7681..."
exec python3 /webui/app.py
