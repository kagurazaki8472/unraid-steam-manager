#!/bin/bash
ACTION=$1
NAME=$2
LGSM_CODE=$3
BASE_DIR="/serverdata/servers"

if [ "$ACTION" == "add" ] && [ -n "$NAME" ] && [ -n "$LGSM_CODE" ]; then
    mkdir -p "${BASE_DIR}/${NAME}"
    cd "${BASE_DIR}/${NAME}" || exit 1
    wget -O linuxgsm.sh https://linuxgsm.sh && chmod +x linuxgsm.sh
    bash linuxgsm.sh "${LGSM_CODE}"
    ./"${LGSM_CODE}" auto-install
    echo "Installed ${NAME}! Run './${LGSM_CODE} start' inside ${BASE_DIR}/${NAME} to launch."
else
    echo "Usage: manager add <custom_folder_name> <lgsm_server_code>"
    echo "Find server codes at: https://linuxgsm.com"
fi
