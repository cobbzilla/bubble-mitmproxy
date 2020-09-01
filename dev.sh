#!/usr/bin/env bash

SETUP_VENV=${1:-1}

set -o errexit
set -o pipefail
set -o nounset
set -o xtrace

echo "Creating dev environment in ./venv..."

if [[ ${SETUP_VENV} != "0" ]] ; then
  python3 -m venv venv
else
  echo "Skipping venv creation"
fi
. venv/bin/activate
if [[ ${SETUP_VENV} != "0" ]] ; then
  pip3 install -U pip setuptools
  pip3 install -r requirements.txt
else
  echo "Skipping pip setup"
fi

echo ""
echo "  * Created virtualenv environment in ./venv."
echo "  * Installed all dependencies into the virtualenv."
echo "  * You can now activate the $(python3 --version) virtualenv with this command: \`. venv/bin/activate\`"
