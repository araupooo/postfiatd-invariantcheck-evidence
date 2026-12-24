#!/usr/bin/env bash
# Fetch postfiatd at the pinned commit, verify HEAD, and grep anchor
# symbols as spot checks. The greps are anchors only: they do not
# verify every line cited in REPORT.md.
set -euo pipefail
PIN=0085a1ff885d6a446369cf73a4430f75af22be55
WORK="$(mktemp -d)"
git init -q "$WORK"
cd "$WORK"
git remote add origin https://github.com/postfiatorg/postfiatd.git
git fetch -q --depth 1 origin "$PIN"
git checkout -q FETCH_HEAD
HEAD_SHA="$(git rev-parse HEAD)"
echo "$HEAD_SHA"
test "$HEAD_SHA" = "$PIN"
echo "PIN VERIFIED: HEAD == $PIN"
grep -n "using InvariantChecks" src/xrpld/app/tx/detail/InvariantCheck.h
grep -n "getInvariantChecks" src/xrpld/app/tx/detail/InvariantCheck.h
grep -n "ApplyContext::checkInvariants" src/xrpld/app/tx/detail/ApplyContext.cpp
grep -n "failInvariantCheck" src/xrpld/app/tx/detail/ApplyContext.cpp
grep -n "checkInvariants(result, fee)" src/xrpld/app/tx/detail/Transactor.cpp
grep -n "tecINVARIANT_FAILED = 147" include/xrpl/protocol/TER.h
grep -n "tefINVARIANT_FAILED" include/xrpl/protocol/TER.h
grep -n "XRPNotCreated::finalize" src/xrpld/app/tx/detail/InvariantCheck.cpp
grep -n "class ValidVault" src/xrpld/app/tx/detail/InvariantCheck.h
echo "UPSTREAM PIN CHECK PASS"
