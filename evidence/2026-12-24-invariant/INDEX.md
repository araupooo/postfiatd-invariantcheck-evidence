# Claim index — InvariantCheck

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. InvariantCheck.cpp/.h are the
transactor-detail files unless pathed.

| Claim | Citation; harness case | Status |
|---|---|---|
| visitEntry/finalize interface (A1) | InvariantCheck.h:43-94 | documented-only |
| checkInvariants asserts tes/tec, runs tuple (A1) | ApplyContext.cpp:151-163; framework_all_finalizers_run_no_shortcircuit | verified |
| All finalizers constructed, no short-circuit (A1) | ApplyContext.cpp:97-136; framework_all_finalizers_run_no_shortcircuit | verified |
| Exception in invariant maps to failure (A1) | ApplyContext.cpp:137-146; framework_exception_maps_to_failure | verified |
| Run only when applied; tec reset fee-only, recheck; tef not applied (A1,A5) | Transactor.cpp:1375-1401; transactor_reset_fee_only_then_recheck, partial_mutation_discarded_on_tec_reset | verified |
| First failure tec, second failure tef not in ledger (A1) | ApplyContext.cpp:83-94; fail_mapping_first_failure_tec, fail_mapping_second_tef | verified |
| 24 registered checkers, tuple order (A2) | InvariantCheck.h:930-968; registry_order_24 | verified |
| Privilege bitmask and hasPrivilege (A2) | InvariantCheck.cpp:71-123 | documented-only |
| TransactionFeeCheck negative/over-specified/>=INITIAL_XRP, less allowed (A3) | InvariantCheck.cpp:128-172; fee_negative_fails, fee_exceeds_specified_fails, fee_less_than_specified_allowed, fee_at_initial_xrp_fails | verified |
| XRPNotCreated net>0 or destroyed!=fee, 128-bit (A3) | InvariantCheck.h:122-132; .cpp:176-263; xrp_created_positive_fails, xrp_net_mismatch_fee_fails, xrp_destroy_equals_fee_passes | verified |
| XRPBalanceChecks native 0..INITIAL_XRP (A3) | InvariantCheck.cpp:265-313; SystemParameters.h:44-45; xrp_balance_bounds_and_native | verified |
| LedgerEntryTypesMatch mismatch/invalid added (A3) | InvariantCheck.cpp:626-680; ledger_entry_type_mismatch_and_invalid_added | verified |
| AccountRootsNotDeleted must/may/no privilege (A3) | InvariantCheck.cpp:452-501; account_root_deleted_no_privilege_fails, must_delete_exactly_one, may_delete_zero_or_one_not_two | verified |
| AccountRootsDeletedClean leftover, enforce-gated (A3,A4) | InvariantCheck.cpp:504-623; deleted_clean_leftover_enforced_fails, deleted_clean_leftover_unenforced_passes | verified |
| ValidNewAccountRoot count/privilege/sequence/flags (A3) | InvariantCheck.cpp:1036-1116; new_account_root_rules | verified |
| NoXRPTrustLines (A3) | InvariantCheck.cpp:683-714; xrp_trustline_fails | verified |
| NoDeepFreezeTrustLinesWithoutFreeze (A3) | InvariantCheck.cpp:717-752; deepfreeze_without_freeze_fails | verified |
| TransfersNotFrozen end-to-end, DeepFreeze gate (A3,A4) | InvariantCheck.cpp:755-1033; transfers_frozen_enforced_fails, transfers_frozen_unenforced_passes | verified |
| NoBadOffers negative / XRP-XRP (A3) | InvariantCheck.cpp:315-356; bad_offer_negative_or_xrp_xrp | verified |
| NoZeroEscrow bounds incl IOU/MPT; bad_ overwrite observation (A3) | InvariantCheck.cpp:359-449,417; zero_or_huge_escrow_fails | verified |
| ValidNFTokenPage link/sort/URI/size; link-deletion gate (A3,A4) | InvariantCheck.cpp:1121-1282; nftoken_page_core_checks, nftoken_page_link_deletion_gated | verified |
| NFTokenCountTracking mint/burn only (A3) | InvariantCheck.cpp:1285-1388; nftoken_count_mint_burn_only | verified |
| ValidClawback single line/token, non-negative holder (A3) | InvariantCheck.cpp:1391-1466; clawback_single_and_nonnegative | verified |
| ValidMPTIssuance privilege gates (A3) | InvariantCheck.cpp:1469-1662; mpt_privilege_gates | verified |
| ValidPermissionedDomain credentials 1..10 sorted unique (A3) | InvariantCheck.cpp:1665-1763; permissioned_domain_credentials | verified |
| ValidPermissionedDEX hybrid/domain (A3) | InvariantCheck.cpp:1860-1940; permissioned_dex_domain_required | verified |
| ValidAMM result gate + fixAMMv1_3 enforce (A3,A4) | InvariantCheck.cpp:1943-2247; amm_result_and_enforce_gates | verified |
| NoModifiedUnmodifiableFields, create/delete ignored (A3) | InvariantCheck.cpp:2250-2363; unmodifiable_creation_deletion_ignored | verified |
| ValidPseudoAccounts SingleAssetVault gate (A3,A4) | InvariantCheck.cpp:1766-1857; pseudo_accounts_enforce_gate | verified |
| ValidLoanBroker consistency/negatives (A3) | InvariantCheck.cpp:2366-2555; loan_broker_negative_fails | verified |
| ValidLoan zero payments => zero principal (A3) | InvariantCheck.cpp:2558-2677; loan_zero_payment_principal_zero | verified |
| ValidVault single/type/empty/delete, enforce gate (A3,A4) | InvariantCheck.cpp:2680-3598; vault_single_and_enforce | verified |
| enforce pattern: log/assert always, fail only if enabled (A4) | InvariantCheck.cpp:50-69 | documented-only |
| Exact TER values tef -182, tes 0, tec 147 (A6) | TER.h:166-187,244,313; exact_result_codes | verified |
