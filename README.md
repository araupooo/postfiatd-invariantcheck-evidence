# Postfiatd InvariantCheck evidence pack

InvariantCheck rules at a pinned commit: when invariants
run in transactor apply, the 24 registered checkers and
their order, each invariant's trigger conditions and
exact checks (fee, XRP not created and balances, account
roots, trust lines, offers, escrow, NFToken, clawback,
MPT, permissioned domain/DEX, AMM, unmodifiable fields,
pseudo-accounts, loan broker, loan, vault), feature
gates and the enforce pattern, failure handling
(tecINVARIANT_FAILED reset to fee-only, then
tefINVARIANT_FAILED), partial-mutation handling, and
negative cases. Evidence:
`evidence/2026-12-24-invariant/` (REPORT.md, INDEX.md,
harness/model.py, scripts/verify-upstream-pin.sh,
unedited logs, MANIFEST.sha256, clean-clone transcript
archived in repo; the clean-clone check also runs in
CI). CI: harness, upstream pin, manifest, tamper
detection, clean clone; separate tamper-abort
expected-failure workflow. `ci-evidence.md` at the
repository root archives the verification evidence for
this pack: harness result and digest, manifest and
tamper checks, and clean-clone evidence.
