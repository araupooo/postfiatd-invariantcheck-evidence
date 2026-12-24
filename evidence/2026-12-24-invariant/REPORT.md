# Postfiatd InvariantCheck evidence pack

Pinned postfiatd commit
`0085a1ff885d6a446369cf73a4430f75af22be55`. All citations
are file:line in that pinned tree, verified by reading the
local checkout. Labels: [FAKTA] = directly in cited source;
[ESTIMASI] = modelled number, never a measurement;
[ANALISIS] = interpretation. Harness cases are named in
INDEX.md; the harness is a synthetic offline model and does
not execute postfiatd code.

Path shorthand: transactors `src/xrpld/app/tx/detail/`,
protocol `include/xrpl/protocol/`.
`InvariantCheck.cpp` (3599 lines) and `InvariantCheck.h`
(972 lines) below are the transactor-detail files unless a
path is given.

## A1. Framework: when invariants run

[FAKTA] Each checker implements `visitEntry(isDelete,
before, after)` per modified ledger entry and
`finalize(tx, result, fee, view, journal) -> bool` after
all entries are visited (InvariantCheck.h:43-94, prototype
shown under `GENERATING_DOCS`).

[FAKTA] `ApplyContext::checkInvariants` asserts the result
is tesSUCCESS or a tec claim, then runs the helper over
the whole tuple (ApplyContext.cpp:151-163). The helper
first calls every checker's `visitEntry` for every visited
entry, then constructs an array of *all* `finalize` results
before `all_of` — deliberately not a short-circuit fold, so
every failed invariant logs, not only the first
(ApplyContext.cpp:97-136). Any false finalizer, or any
`std::exception` thrown inside, maps through
`failInvariantCheck` (ApplyContext.cpp:127-146).

[FAKTA] In `Transactor::operator()`, invariants run only
when `applied` (tesSUCCESS, or tec after the hard-fail /
reapply handling): first `checkInvariants(result, fee)`;
on `tecINVARIANT_FAILED` the context is reset (mutations
discarded, fee possibly adjusted) and invariants are
checked again on the fee-only claim; a non-tes/non-tec
result after that sets `applied = false`, so the
transaction is not applied (Transactor.cpp:1375-1401).
Partial mutation from the first attempt therefore does
not survive a tec invariant failure: only the reset
fee claim can be applied, and only if it re-passes.

[FAKTA] Failure mapping (`failInvariantCheck`,
ApplyContext.cpp:83-94): a first failure from tesSUCCESS
or another tec becomes `tecINVARIANT_FAILED` (fee claim
path above); a failure when the incoming result is already
`tecINVARIANT_FAILED` or `tefINVARIANT_FAILED` becomes
`tefINVARIANT_FAILED`, which the comment states does not
get included in a ledger. So the same broken invariant
seen twice escalates tec -> tef, it does not loop.

[ANALISIS] There is no per-transaction opt-out and no
"disabled invariant" switch in this framework: all 24
registered checkers visit every applied transaction.
What varies is enforcement inside individual finalizers
(A4): some log/assert but return true unless a feature is
enabled. A checker that is present but unenforced is not
the same as a checker that is absent.

## A2. Registered invariants and order

[FAKTA] `InvariantChecks` is a tuple of exactly 24
checkers, in this order (InvariantCheck.h:930-954):
TransactionFeeCheck, AccountRootsNotDeleted,
AccountRootsDeletedClean, LedgerEntryTypesMatch,
XRPBalanceChecks, XRPNotCreated, NoXRPTrustLines,
NoDeepFreezeTrustLinesWithoutFreeze, TransfersNotFrozen,
NoBadOffers, NoZeroEscrow, ValidNewAccountRoot,
ValidNFTokenPage, NFTokenCountTracking, ValidClawback,
ValidMPTIssuance, ValidPermissionedDomain,
ValidPermissionedDEX, ValidAMM,
NoModifiedUnmodifiableFields, ValidPseudoAccounts,
ValidLoanBroker, ValidLoan, ValidVault.
`getInvariantChecks()` returns a fresh tuple instance
(InvariantCheck.h:964-968). Tuple order is visit/finalize
construction order; because finalizers do not
short-circuit (A1), order affects log order, not which
failures are reported. Note tuple order differs from
class declaration order (e.g. XRPBalanceChecks precedes
XRPNotCreated in the tuple; ValidPseudoAccounts follows
NoModifiedUnmodifiableFields).

[FAKTA] Privileges are a bitmask local to
InvariantCheck.cpp:71-97 (noPriv, createAcct,
createPseudoAcct, mustDeleteAcct, mayDeleteAcct,
overrideFreeze, changeNFTCounts, createMPTIssuance,
destroyMPTIssuance, mustAuthorizeMPT, mayAuthorizeMPT,
mayDeleteMPT, mustModifyVault, mayModifyVault), matched
against the transaction macro's privilege field by
`hasPrivilege` (InvariantCheck.cpp:103-123). Several
invariants are therefore transaction-type-privilege
checks, not universal bans.

## A3. Individual invariants

Core / XRP:

- [FAKTA] TransactionFeeCheck (InvariantCheck.h:96;
  .cpp:128-172): visitEntry is a no-op; finalize fails on
  negative fee, fee >= INITIAL_XRP, or fee greater than
  the transaction's specified `sfFee`. Charging less than
  specified is allowed.
- [FAKTA] XRPNotCreated (.h:122; .cpp:176-263): sums net
  XRP over modified account roots, payment channels
  (amount minus balance) and XRP escrows, ignoring
  paychan/escrow deletions in the after leg; finalize
  fails if net > 0 (XRP created) or if `-net != fee`
  (destroyed amount must equal exactly the fee). The
  accumulator is 128-bit so a wrapping total is still
  caught (.h:129-132).
- [FAKTA] XRPBalanceChecks (.h:216; .cpp:265-313): before
  and after account-root balances must be native XRP
  between 0 and INITIAL_XRP inclusive. INITIAL_XRP is
  100 billion XRP in drops (SystemParameters.h:44-45).
- [FAKTA] LedgerEntryTypesMatch (.h:240; .cpp:626-680):
  before/after types must match; an added entry must be
  a valid ledger-entry type.

Account roots:

- [FAKTA] AccountRootsNotDeleted (.h:152; .cpp:452-501):
  mustDeleteAcct + tesSUCCESS requires exactly one
  deleted root; mayDeleteAcct + tesSUCCESS allows zero or
  one; otherwise any deleted root fails.
- [FAKTA] AccountRootsDeletedClean (.h:182;
  .cpp:504-623): a deleted account must leave no directly
  accessible objects, zero balance, zero owner count, no
  NFToken pages in range, and its pseudo-account linked
  object (AMM/vault etc.) must also be deleted — but
  finalize only fails when enforced (A4).
- [FAKTA] ValidNewAccountRoot (.h:451; .cpp:1036-1116):
  at most one new root; creation requires createAcct /
  createPseudoAcct privilege (or ValidatorVote) and
  tesSUCCESS; starting sequence is 0 for pseudo-accounts,
  ledger sequence with featureDeletableAccounts, else 1;
  pseudo-account flags must be exactly
  lsfDisableMaster|lsfDefaultRipple|lsfDepositAuth when
  the pseudo rules apply.

Trust lines / offers / escrow:

- [FAKTA] NoXRPTrustLines (.h:267; .cpp:683-714): an
  after-state ltRIPPLE_STATE whose low or high limit
  issue is XRP fails.
- [FAKTA] NoDeepFreezeTrustLinesWithoutFreeze (.h:294;
  .cpp:717-752): deep-freeze flag without the normal
  freeze flag on an after-state trust line fails.
- [FAKTA] TransfersNotFrozen (.h:320; .cpp:755-1033):
  balance changes on trust lines are collected end-to-end
  (both sides, direction matters) and validated against
  freeze state in finalize; enforcement is gated on
  featureDeepFreeze (A4), detection/logging is not.
- [FAKTA] NoBadOffers (.h:402; .cpp:315-356): before and
  after offers must have non-negative TakerPays/TakerGets
  and must not be XRP-for-XRP.
- [FAKTA] NoZeroEscrow (.h:426; .cpp:359-449): escrow
  amount must be positive (XRP: 0 < amount <
  INITIAL_XRP; IOU: positive, non-bad currency; MPT:
  positive, within max). It also range-checks MPT
  issuance outstanding/locked and MPToken amount/locked.
  [ANALISIS] At .cpp:417 the locked-amount branch assigns
  `bad_ = outstanding < *locked` rather than OR-ing, so a
  previously-set bad_ from an earlier entry in the same
  visit sequence can be overwritten to false by a later
  healthy MPT issuance entry; the harness does not model
  this overwrite and it is reported here as a source
  observation, not a proven live exploit.

NFToken / clawback / MPT:

- [FAKTA] ValidNFTokenPage (.h:485; .cpp:1121-1282):
  page owner association/link order, tokens in correct
  page, sorted, non-empty URI, page size 1..32; the
  deleted-final-page and lost-next-link checks only fail
  when fixNFTokenPageLinks is enabled (.cpp:1265-1279).
- [FAKTA] NFTokenCountTracking (.h:524; .cpp:1285-1388):
  minted/burned counts change only under NFTokenMint /
  NFTokenBurn; successful mint/burn must increase the
  respective count, failed mint/burn must not change it.
- [FAKTA] ValidClawback (.h:555; .cpp:1391-1466): at
  most one trust line and at most one MPToken changed;
  holder balance after clawback must be non-negative.
- [FAKTA] ValidMPTIssuance (.h:576; .cpp:1469-1662):
  MPToken must not be created for the issuer (enforced
  under SingleAssetVault/LendingProtocol, .cpp:1508-1522);
  issuance create/delete and MPToken authorize
  create/delete require the matching privileges (A2),
  with escrow-finish and issuer/holder submitter rules.

Domain / DEX / AMM / pseudo / fields:

- [FAKTA] ValidPermissionedDomain (.h:613;
  .cpp:1665-1763): AcceptedCredentials length 1..10,
  sorted, no duplicates; empty credentials means no rules
  and violates the invariant.
- [FAKTA] ValidPermissionedDEX (.h:666; .cpp:1860-1940):
  hybrid offers must be well-formed, the referenced
  domain must exist, and domain/non-domain transaction
  shapes must match the offer type.
- [FAKTA] ValidAMM (.h:688; .cpp:1943-2247): finalize
  returns true immediately unless result is tesSUCCESS or
  tecINCOMPLETE; then dispatches by transaction type
  (create/deposit/withdraw/clawback/bid/vote/delete/DEX)
  with enforcement gated on fixAMMv1_3 (.cpp:2213-2247).
- [FAKTA] NoModifiedUnmodifiableFields (.h:758;
  .cpp:2250-2363): creation and deletion are ignored;
  on modification, fields declared unmodifiable for the
  entry type must not change presence or value, with
  lending-protocol-gated field sets (.cpp:2283-2358).
- [FAKTA] ValidPseudoAccounts (.h:646; .cpp:1766-1857):
  pseudo-accounts must have valid, consistent properties
  and only pseudo-accounts may look like pseudo-accounts;
  enforcement gated on featureSingleAssetVault
  (.cpp:1840-1855).

Loan / vault:

- [FAKTA] ValidLoanBroker (.h:787; .cpp:2366-2555):
  zero-owner-count directory shape, broker existence,
  sequence, non-negative debt total and cover available,
  valid vault ID, cover bounds.
- [FAKTA] ValidLoan (.h:837; .cpp:2558-2677):
  PaymentRemaining == 0 implies PrincipalOutstanding
  == 0; overpayment flag and other immutable loan fields
  must not change improperly.
- [FAKTA] ValidVault (.h:878; .cpp:2680-3598): single
  vault per operation, correct transaction type per
  operation (create/set/deposit/withdraw/clawback/delete),
  created vault empty and linked to pseudo-account and
  share issuance, deletion requires no shares/assets,
  immutable data, asset/share bounds; enforcement gated
  on featureSingleAssetVault, unenforced failures return
  true via `return !enforce` paths (.cpp:2775-2811,
  3582-3596).

## A4. Feature gates and enforcement

[FAKTA] The `enforce` pattern is documented at
InvariantCheck.cpp:50-69: `XRPL_ASSERT(enforce)` fires in
debug/test builds even when the amendment is off, while
release finalize only fails when enforce is true. Gates
found in finalize paths: AccountRootsDeletedClean —
featureInvariantsV1_1 || featureSingleAssetVault ||
featureLendingProtocol (.cpp:525-528); TransfersNotFrozen
— featureDeepFreeze (.cpp:808-809); ValidNewAccountRoot
pseudo rules — featureSingleAssetVault ||
featureLendingProtocol, starting sequence —
featureDeletableAccounts (.cpp:1074-1090);
ValidNFTokenPage link deletion — fixNFTokenPageLinks
(.cpp:1265); ValidMPTIssuance issuer-token —
featureSingleAssetVault || featureLendingProtocol
(.cpp:1508-1509), escrow-finish — featureLendingProtocol
(.cpp:1572-1576); ValidPseudoAccounts and ValidVault —
featureSingleAssetVault (.cpp:1840, 2775); ValidAMM —
fixAMMv1_3 (.cpp:2219); NoModifiedUnmodifiableFields
lending field sets — featureLendingProtocol
(.cpp:2292-2343). Checkers not listed here fail
unconditionally when their condition is met.

[ANALISIS] Negative case that follows: with the relevant
feature off, the same state change can be logged at fatal
level (and assert in debug) yet still be applied in
release, because finalize returns true. "Invariant
present in source" must therefore never be reported as
"invariant enforced on a given ledger" without the gate.

## A5. Negative-case summary

[FAKTA] Negative fee / fee above specified / fee >=
INITIAL_XRP: TransactionFeeCheck false. Net XRP created
or destroyed != fee: XRPNotCreated false. Deleted root
without privilege, must-delete deleting 0 or 2,
may-delete deleting 2: AccountRootsNotDeleted false.
Leftover objects after deletion: false only when
enforced. Non-native or out-of-range balance, type
mismatch/invalid added type, XRP trust line, deep freeze
without freeze, negative or XRP/XRP offer, zero/huge
escrow: respective checker false. Two new roots, illegal
creation, wrong starting sequence/flags:
ValidNewAccountRoot false. Bad NFToken page link/sort/
URI/size: false; deleted final page/lost link: false
only with fixNFTokenPageLinks. Count change outside
mint/burn, successful mint not increasing, failed mint
changing count: NFTokenCountTracking false. Clawback
touching two lines or leaving negative holder: false.
MPT create/delete/authorize without privilege: false.
Empty/oversized/unsorted/duplicate domain credentials:
false. Hybrid offer with missing domain: false. AMM
violation on tesSUCCESS/tecINCOMPLETE: false only with
fixAMMv1_3; other results pass ValidAMM immediately.
Unmodifiable field changed on modification: false;
creation/deletion ignored. LoanBroker negative debt/cover,
Loan zero payments with principal outstanding, Vault
multi-vault/wrong-type/non-empty creation: false subject
to the vault enforce gate. Any false finalizer or thrown
exception: tecINVARIANT_FAILED first, reset to fee-only
and recheck; second failure: tefINVARIANT_FAILED, not
applied and not included in a ledger.

## A6. Exact result codes

[FAKTA] TER.h: tefINVARIANT_FAILED is sequential in the
tef block starting tefFAILURE = -199 (TER.h:166-187),
value -182; tesSUCCESS 0 (TER.h:244);
tecINVARIANT_FAILED = 147 (TER.h:313). Harness case
exact_result_codes pins these.

## What this does not prove

- The harness is a synthetic model of the cited branches;
  it does not compile or execute postfiatd and does not
  prove the pinned tree builds or that any live ledger
  has ever failed an invariant.
- Complex finalizers (TransfersNotFrozen end-to-end
  validation, ValidAMM sub-checks, ValidVault per-operation
  rules, ValidLoanBroker directory walk) are documented
  from their entry points and failure messages; the model
  pins their gates and headline conditions, not every
  internal arithmetic branch.
- Amendment enablement on any network, and therefore
  which gated invariants are enforced there, is not
  assessed.
- The NoZeroEscrow bad_ overwrite (.cpp:417) is a source
  observation; reachability with a preceding bad entry in
  the same transaction is not proven here.
- Line citations are for the pinned commit only; other
  commits may differ.
