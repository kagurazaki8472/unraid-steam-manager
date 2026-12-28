#!/bin/bash
set -e

mkdir -p /serverdata/servers

echo "Starting Web Management Console on port 7681..."
exec ttyd -p 7681 -c "${WEB_USER}:${WEB_PASS}" bash
