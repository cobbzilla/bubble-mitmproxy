#!/bin/bash

BUBBLE_VERSION=1.1.3

if [[ -z "${BUBBLE_DIST_HOME}" ]] ; then
  BUBBLE_DIST_HOME=${1:?no BUBBLE_DIST_HOME provided}
fi

MITM_DIST="${BUBBLE_DIST_HOME}/releases/${BUBBLE_VERSION}/mitmproxy/mitmproxy.zip"
MITM_DIST_DIR="$(dirname ${MITM_DIST})"
if [[ ! -d "${MITM_DIST_DIR}" ]] ; then
  mkdir -p ${MITM_DIST_DIR}
fi

MITM_DIR="$(cd "$(dirname "${0}")" && pwd)"
MITM="$(basename "${MITM_DIR}")"

# exclude timestamps/etc and dir entries from zip consideration, ensures zip file is the same in dev and jenkins
git config zip.command "zip -X -D"

if [[ $(whoami) == "jenkins" ]] ; then
  # jenkins normally checks out a detached branch -- checkout named branch here
  git checkout --track remotes/origin/bubble
fi

cd ${MITM_DIR} && \
  git archive --format=zip -o ${MITM_DIST} bubble && \
  cat ${MITM_DIST} | sha256sum | cut -f1 -d' ' | tr -d '\n' > "${MITM_DIST}.sha256"
