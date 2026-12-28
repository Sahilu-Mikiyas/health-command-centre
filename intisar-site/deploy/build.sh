#!/usr/bin/env bash
# How Intisar's site gets onto Vercel (project "intisar-realtor").
#
# The Vercel project is not linked to GitHub. A deployment uploads only two small
# files: this script and the vercel.json beside it. At build time this script
# downloads one fixed commit of this public repository, builds intisar-site, and
# hands Vercel the finished pages.
#
# To publish a newer version: push the commit, set REF to its full id, and create
# a new production deployment from these two files.
set -euo pipefail
REPO="Sahilu-Mikiyas/health-command-centre"
REF="${REF:-PUT_THE_FULL_COMMIT_ID_HERE}"

rm -rf src dist && mkdir src
if [ -n "${SRC_TARBALL:-}" ]; then
  cat "$SRC_TARBALL"                      # local rehearsal
else
  curl -fsSL "https://codeload.github.com/$REPO/tar.gz/$REF"
fi | tar -xz -C src --strip-components=1

cd src/intisar-site
npm ci --no-audit --no-fund
npm run build
mv dist ../../dist
