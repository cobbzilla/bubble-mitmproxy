#!/bin/bash

IS_DEV=0
if [[ -z ${BUILD_NUMBER} ]] ; then
  BUILD_NUMBER="dev"
  IS_DEV=1
fi
BUBBLE_VERSION=1.1.4.${BUILD_NUMBER}

if [[ -z "${BUBBLE_DIST_HOME}" ]] ; then
  BUBBLE_DIST_HOME=${1:?no BUBBLE_DIST_HOME provided}
fi

MITM_DIST_TOP="${BUBBLE_DIST_HOME}/releases/mitmproxy"
MITM_DIST="${MITM_DIST_TOP}/${BUBBLE_VERSION}/mitmproxy.zip"
MITM_DIST_DIR="$(dirname ${MITM_DIST})"
if [[ ! -d "${MITM_DIST_DIR}" ]] ; then
  mkdir -p ${MITM_DIST_DIR}
fi

MITM_DIR="$(cd "$(dirname "${0}")" && pwd)"
MITM="$(basename "${MITM_DIR}")"

cd ${MITM_DIR} && \
  rm -rf build && mkdir build && \
  rsync -avzc mitmproxy \
    --exclude="mitmproxy/contrib" \
    --exclude="mitmproxy/tools" \
    --exclude="mitmproxy/test" \
    --exclude="mitmproxy/addons/onboardingapp" \
    build/ && \
  cp -R pathod build && \
  cp -R dev* build && \
  cp -R setup* build && \
  cp -R requirements.txt build && \
  cp -R LICENSE build && \
  cp -R README* build && \
  cd build &&
  rm -f ${MITM_DIST} && \
  zip ${MITM_DIST} -D -X -r . && \
  cat ${MITM_DIST} | sha256sum | cut -f1 -d' ' | tr -d '\n' > "${MITM_DIST}.sha256"

if [[ ${IS_DEV} -eq 0 ]] ; then
  cd ${MITM_DIST_TOP} && rm -f latest && ln -sf ${BUBBLE_VERSION} latest
  echo "${BUBBLE_VERSION}" > latest.txt
fi
