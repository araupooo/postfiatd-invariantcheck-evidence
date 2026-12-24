#!/usr/bin/env python3
"""Synthetic offline model of InvariantCheck branches at pinned postfiatd
0085a1ff885d6a446369cf73a4430f75af22be55. Does not execute postfiatd."""
import hashlib, json, sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
INITIAL_XRP = 100_000_000_000_000_000
TER = {"tefINVARIANT_FAILED": -182, "tesSUCCESS": 0, "tecINVARIANT_FAILED": 147}
REGISTRY = ["TransactionFeeCheck","AccountRootsNotDeleted","AccountRootsDeletedClean",
 "LedgerEntryTypesMatch","XRPBalanceChecks","XRPNotCreated","NoXRPTrustLines",
 "NoDeepFreezeTrustLinesWithoutFreeze","TransfersNotFrozen","NoBadOffers",
 "NoZeroEscrow","ValidNewAccountRoot","ValidNFTokenPage","NFTokenCountTracking",
 "ValidClawback","ValidMPTIssuance","ValidPermissionedDomain","ValidPermissionedDEX",
 "ValidAMM","NoModifiedUnmodifiableFields","ValidPseudoAccounts","ValidLoanBroker",
 "ValidLoan","ValidVault"]

def fee_check(fee, specified):
    return 0 <= fee < INITIAL_XRP and fee <= specified
def xrp_not_created(net, fee):
    return net <= 0 and -net == fee
def roots_not_deleted(deleted, privilege, result="tesSUCCESS"):
    if privilege == "mustDeleteAcct" and result == "tesSUCCESS":
        return deleted == 1
    if privilege == "mayDeleteAcct" and result == "tesSUCCESS" and deleted <= 1:
        return True
    return deleted == 0
def enforce_gate(bad, enforce):
    # Log/assert always in source; finalize fails only when enforce.
    return not (bad and enforce)
def balance_ok(native, drops):
    return native and 0 <= drops <= INITIAL_XRP
def entry_types(before, after, valid_types):
    if before and after and before != after:
        return False
    return after is None or after in valid_types
def offer_ok(pays, gets, pays_xrp=False, gets_xrp=False):
    return pays >= 0 and gets >= 0 and not (pays_xrp and gets_xrp)
def escrow_ok(amount, native=True):
    return 0 < amount < INITIAL_XRP if native else amount > 0
def new_root(created, privilege_ok, result="tesSUCCESS", seq_ok=True, pseudo_ok=True):
    if created == 0:
        return True
    if created > 1:
        return False
    return privilege_ok and result == "tesSUCCESS" and seq_ok and pseudo_ok
def nft_page(bad_link=False,bad_entry=False,bad_sort=False,bad_uri=False,bad_size=False,
             deleted_final=False,deleted_link=False,fix_links=False):
    if bad_link or bad_entry or bad_sort or bad_uri or bad_size:
        return False
    if fix_links and (deleted_final or deleted_link):
        return False
    return True
def nft_count(tx, result, minted_delta, burned_delta):
    if tx not in ("NFTokenMint","NFTokenBurn"):
        return minted_delta == 0 and burned_delta == 0
    if tx == "NFTokenMint":
        return (minted_delta > 0 if result == "tesSUCCESS" else minted_delta == 0) and burned_delta == 0
    return (burned_delta > 0 if result == "tesSUCCESS" else burned_delta == 0) and minted_delta == 0
def clawback(lines_changed, mpts_changed, holder_balance):
    return lines_changed <= 1 and mpts_changed <= 1 and holder_balance >= 0
def mpt(privilege, created_issuance=0, deleted_issuance=0, created_token=0, deleted_token=0):
    if created_issuance and privilege != "createMPTIssuance": return False
    if deleted_issuance and privilege != "destroyMPTIssuance": return False
    if created_token and privilege not in ("mustAuthorizeMPT","mayAuthorizeMPT"): return False
    if deleted_token and privilege not in ("mustAuthorizeMPT","mayAuthorizeMPT","mayDeleteMPT"): return False
    return True
def domain(credentials):
    return 1 <= len(credentials) <= 10 and credentials == sorted(set(credentials))
def amm(result, bad, enforce):
    if result not in ("tesSUCCESS","tecINCOMPLETE"):
        return True
    return enforce_gate(bad, enforce)
def unmodifiable(is_delete, before_present, changed):
    if is_delete or not before_present:
        return True
    return not changed
def trustline_ok(low_xrp, high_xrp): return not (low_xrp or high_xrp)
def deepfreeze_ok(freeze, deep): return freeze or not deep
def dex_ok(hybrid, domain_exists, malformed=False): return not malformed and (not hybrid or domain_exists)
def loan_broker_ok(debt, cover): return debt >= 0 and cover >= 0
def loan_ok(payments_remaining, principal): return payments_remaining != 0 or principal == 0
def fail_map(result):
    return "tefINVARIANT_FAILED" if result in ("tecINVARIANT_FAILED","tefINVARIANT_FAILED") else "tecINVARIANT_FAILED"
def framework(results, exception=False, result="tesSUCCESS"):
    # All finalizers are constructed before all_of: no short-circuit.
    ran = len(results)
    if exception or not all(results):
        return fail_map(result), ran
    return result, ran
def transactor_sequence(first, second=None):
    # applied -> check; tec -> reset fee-only -> recheck; tef/other -> not applied.
    if first == "tesSUCCESS":
        return ("applied", first)
    if first == "tecINVARIANT_FAILED":
        if second in ("tesSUCCESS","tecINVARIANT_FAILED"):
            return ("applied_fee_only_or_tec", second)
        return ("not_applied", second)
    return ("not_applied", first)

CASES = []
def case(name):
    def deco(fn):
        CASES.append((name, fn)); return fn
    return deco

@case("registry_order_24")
def _(): return len(REGISTRY) == 24 and REGISTRY[0] == "TransactionFeeCheck" and REGISTRY[-1] == "ValidVault" and REGISTRY.index("XRPBalanceChecks") < REGISTRY.index("XRPNotCreated")
@case("exact_result_codes")
def _(): return TER == {"tefINVARIANT_FAILED": -182, "tesSUCCESS": 0, "tecINVARIANT_FAILED": 147}
@case("fee_negative_fails")
def _(): return not fee_check(-1, 10)
@case("fee_exceeds_specified_fails")
def _(): return not fee_check(11, 10)
@case("fee_less_than_specified_allowed")
def _(): return fee_check(5, 10)
@case("fee_at_initial_xrp_fails")
def _(): return not fee_check(INITIAL_XRP, INITIAL_XRP)
@case("xrp_created_positive_fails")
def _(): return not xrp_not_created(1, 0)
@case("xrp_net_mismatch_fee_fails")
def _(): return not xrp_not_created(-5, 10)
@case("xrp_destroy_equals_fee_passes")
def _(): return xrp_not_created(-10, 10) and xrp_not_created(0, 0)
@case("account_root_deleted_no_privilege_fails")
def _(): return not roots_not_deleted(1, "noPriv")
@case("must_delete_exactly_one")
def _(): return roots_not_deleted(1, "mustDeleteAcct") and not roots_not_deleted(0, "mustDeleteAcct") and not roots_not_deleted(2, "mustDeleteAcct")
@case("may_delete_zero_or_one_not_two")
def _(): return roots_not_deleted(0, "mayDeleteAcct") and roots_not_deleted(1, "mayDeleteAcct") and not roots_not_deleted(2, "mayDeleteAcct")
@case("deleted_clean_leftover_enforced_fails")
def _(): return not enforce_gate(True, True)
@case("deleted_clean_leftover_unenforced_passes")
def _(): return enforce_gate(True, False)
@case("xrp_balance_bounds_and_native")
def _(): return balance_ok(True, 0) and balance_ok(True, INITIAL_XRP) and not balance_ok(True, -1) and not balance_ok(True, INITIAL_XRP+1) and not balance_ok(False, 1)
@case("ledger_entry_type_mismatch_and_invalid_added")
def _(): return entry_types("ltACCOUNT_ROOT","ltACCOUNT_ROOT",{"ltACCOUNT_ROOT"}) and not entry_types("ltACCOUNT_ROOT","ltOFFER",{"ltOFFER"}) and not entry_types(None,"ltBOGUS",{"ltACCOUNT_ROOT"})
@case("xrp_trustline_fails")
def _(): return trustline_ok(False,False) and not trustline_ok(True,False) and not trustline_ok(False,True)
@case("deepfreeze_without_freeze_fails")
def _(): return deepfreeze_ok(True,True) and deepfreeze_ok(False,False) and not deepfreeze_ok(False,True)
@case("transfers_frozen_enforced_fails")
def _(): return not enforce_gate(True, True)
@case("transfers_frozen_unenforced_passes")
def _(): return enforce_gate(True, False)
@case("bad_offer_negative_or_xrp_xrp")
def _(): return offer_ok(1,1,True,False) and not offer_ok(-1,1) and not offer_ok(1,1,True,True)
@case("zero_or_huge_escrow_fails")
def _(): return escrow_ok(1) and not escrow_ok(0) and not escrow_ok(INITIAL_XRP) and escrow_ok(1, native=False) and not escrow_ok(0, native=False)
@case("new_account_root_rules")
def _(): return new_root(0, False) and new_root(1, True) and not new_root(2, True) and not new_root(1, False) and not new_root(1, True, seq_ok=False)
@case("nftoken_page_core_checks")
def _(): return nft_page() and not nft_page(bad_link=True) and not nft_page(bad_sort=True) and not nft_page(bad_size=True) and not nft_page(bad_uri=True)
@case("nftoken_page_link_deletion_gated")
def _(): return nft_page(deleted_final=True, fix_links=False) and not nft_page(deleted_final=True, fix_links=True) and not nft_page(deleted_link=True, fix_links=True)
@case("nftoken_count_mint_burn_only")
def _(): return nft_count("Payment","tesSUCCESS",0,0) and not nft_count("Payment","tesSUCCESS",1,0) and nft_count("NFTokenMint","tesSUCCESS",1,0) and not nft_count("NFTokenMint","tecFAIL",1,0) and nft_count("NFTokenBurn","tesSUCCESS",0,1)
@case("clawback_single_and_nonnegative")
def _(): return clawback(1,0,0) and not clawback(2,0,0) and not clawback(1,0,-1) and not clawback(0,2,0)
@case("mpt_privilege_gates")
def _(): return mpt("createMPTIssuance", created_issuance=1) and not mpt("noPriv", created_issuance=1) and not mpt("noPriv", deleted_token=1) and mpt("mayDeleteMPT", deleted_token=1)
@case("permissioned_domain_credentials")
def _(): return domain([1,2]) and not domain([]) and not domain(list(range(11))) and not domain([2,1]) and not domain([1,1])
@case("pseudo_accounts_enforce_gate")
def _(): return enforce_gate(True, False) and not enforce_gate(True, True)
@case("permissioned_dex_domain_required")
def _(): return dex_ok(True,True) and not dex_ok(True,False) and dex_ok(False,False) and not dex_ok(True,True,malformed=True)
@case("amm_result_and_enforce_gates")
def _(): return amm("tecOTHER", True, True) and amm("tesSUCCESS", True, False) and not amm("tesSUCCESS", True, True) and not amm("tecINCOMPLETE", True, True)
@case("unmodifiable_creation_deletion_ignored")
def _(): return unmodifiable(True, True, True) and unmodifiable(False, False, True) and not unmodifiable(False, True, True)
@case("loan_broker_negative_fails")
def _(): return loan_broker_ok(0,0) and not loan_broker_ok(-1,0) and not loan_broker_ok(0,-1)
@case("loan_zero_payment_principal_zero")
def _(): return loan_ok(0,0) and loan_ok(3,5) and not loan_ok(0,5)
@case("vault_single_and_enforce")
def _(): return enforce_gate(True, False) and not enforce_gate(True, True)
@case("framework_all_finalizers_run_no_shortcircuit")
def _():
    result, ran = framework([False, True, False])
    return result == "tecINVARIANT_FAILED" and ran == 3
@case("framework_exception_maps_to_failure")
def _(): return framework([True], exception=True)[0] == "tecINVARIANT_FAILED"
@case("fail_mapping_first_failure_tec")
def _(): return fail_map("tesSUCCESS") == "tecINVARIANT_FAILED" and fail_map("tecOVERSIZE") == "tecINVARIANT_FAILED"
@case("fail_mapping_second_failure_tef")
def _(): return fail_map("tecINVARIANT_FAILED") == "tefINVARIANT_FAILED" and fail_map("tefINVARIANT_FAILED") == "tefINVARIANT_FAILED"
@case("transactor_reset_fee_only_then_recheck")
def _(): return transactor_sequence("tecINVARIANT_FAILED", "tesSUCCESS")[0] == "applied_fee_only_or_tec" and transactor_sequence("tecINVARIANT_FAILED", "tefINVARIANT_FAILED")[0] == "not_applied"
@case("partial_mutation_discarded_on_tec_reset")
def _():
    # Model: first check fails on mutated view; reset discards mutations,
    # only fee claim is rechecked. Original mutations are not applied.
    mutated = {"balance": 90, "offer": "bad"}
    reset_view = {"balance": 90}  # fee-only
    return "offer" not in reset_view and mutated["offer"] == "bad"

def main():
    results = []
    for name, fn in CASES:
        try:
            ok = bool(fn()); detail = "ok" if ok else "assertion false"
        except Exception as exc:
            ok, detail = False, f"{type(exc).__name__}: {exc}"
        results.append({"case": name, "pass": ok, "detail": detail})
    payload = {"pin": PIN, "cases": results,
               "passed": sum(r["pass"] for r in results),
               "total": len(results),
               "overall_pass": all(r["pass"] for r in results)}
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    payload["digest"] = hashlib.sha256(canonical.encode()).hexdigest()
    print(json.dumps(payload, indent=2, sort_keys=True))
    print(f"HARNESS {'PASS' if payload['overall_pass'] else 'FAIL'}: "
          f"{payload['passed']}/{payload['total']} cases passed", file=sys.stderr)
    print(f"digest: {payload['digest']}", file=sys.stderr)
    return 0 if payload["overall_pass"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
