#!/bin/bash

if [[ -z "${BUBBLE_DIST_HOME}" ]] ; then
  BUBBLE_DIST_HOME=${1:?no BUBBLE_DIST_HOME provided}
fi
MITM_DIST="${BUBBLE_DIST_HOME}/mitmproxy/mitmproxy.zip"

MITM_DIR="$(cd "$(dirname "${0}")" && pwd)"
MITM="$(basename "${MITM_DIR}")"

cd ${MITM_DIR} && \
  git archive --format=zip -o ${MITM_DIST} bubble && \
  cat ${MITM_DIST} | sha256sum | cut -f1 -d' ' | tr -d '\n' > "${MITM_DIST}.sha256"
