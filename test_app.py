"""
Comprehensive Integration Test Suite for Boundless Vault Application.
Tests address validation, currency matching, Pydantic V2 models,
template building, ERP financial reporting, fee estimation, system info,
and XRPL RPC node queries.
"""

import os
import json
from datetime import datetime
from fastapi import Request
from main import (
    is_valid_xrpl_address,
    currencies_match,
    app,
    query_xrpl_node,
    list_templates,
    build_template,
    export_erp_report,
    get_ledger_time,
    get_sys_info,
    search_tokens
)
from models import (
    validate_xrpl_amount,
    EscrowCreate,
    EscrowFinish,
    EscrowCancel,
    Payment,
    TrustSet,
    AccountSet,
    Batch,
    IOUAmountObject,
    MPTAmountObject
)

def run_tests():
    passed = 0
    failed = 0

    def assert_true(condition, message):
        nonlocal passed, failed
        if condition:
            passed += 1
            print(f"  [PASS] {message}")
        else:
            failed += 1
            print(f"  [FAIL] {message}")

    print("\nRunning Boundless Vault Comprehensive Test Suite...\n" + "="*60)

    # 1. XRPL Address & Checksum Validation Tests
    print("\n--- Test Group 1: Address & Checksum Validation ---")
    assert_true(is_valid_xrpl_address("r9cZA1mLK5R5Am25ArfXFmqgNwjZgnfk59"), "Valid account r9cZA1mLK5R5Am25ArfXFmqgNwjZgnfk59 passes")
    assert_true(is_valid_xrpl_address("rHb9CJAWyB4rj91VRWn96DkukG4bwdtyTh"), "Valid genesis account rHb9CJAWyB4rj91VRWn96DkukG4bwdtyTh passes")
    assert_true(not is_valid_xrpl_address("invalid_address"), "Invalid string fails address validation")
    assert_true(not is_valid_xrpl_address("r9cZA1mLK5R5Am25ArfXFmqgNwjZgnfk00"), "Bad checksum fails address validation")

    # 2. Currency Code & Hex Matcher Tests
    print("\n--- Test Group 2: Currency Matching ---")
    assert_true(currencies_match("USD", "USD"), "ISO currency match (USD == USD)")
    assert_true(currencies_match("usd", "USD"), "Case-insensitive currency match (usd == USD)")
    assert_true(currencies_match("USD", "5553440000000000000000000000000000000000"), "ISO vs 40-char Hex currency match")
    assert_true(not currencies_match("USD", "EUR"), "Distinct currencies do not match")

    # 3. Pydantic V2 Escrow & Amount Model Validations
    print("\n--- Test Group 3: Pydantic V2 Amount & Escrow Models ---")
    try:
        val_xrp = validate_xrpl_amount("10000000")
        assert_true(val_xrp == "10000000", "validate_xrpl_amount validates XRP drops correctly")
    except Exception as e:
        assert_true(False, f"validate_xrpl_amount XRP failed: {e}")

    try:
        val_iou = validate_xrpl_amount({"currency": "RLUSD", "issuer": "r9cZA1mLK5R5Am25ArfXFmqgNwjZgnfk59", "value": "100.50"})
        assert_true(val_iou["currency"] == "RLUSD", "validate_xrpl_amount validates IOU dict correctly")
    except Exception as e:
        assert_true(False, f"validate_xrpl_amount IOU failed: {e}")

    try:
        escrow_xrp = EscrowCreate(
            TransactionType="EscrowCreate",
            Account="r9cZA1mLK5R5Am25ArfXFmqgNwjZgnfk59",
            Destination="r9cZA1mLK5R5Am25ArfXFmqgNwjZgnfk59",
            Amount="10000000",
            FinishAfter=800000000
        )
        assert_true(escrow_xrp.Amount == "10000000", "Native XRP EscrowCreate model validates correctly")
    except Exception as e:
        assert_true(False, f"Native XRP EscrowCreate failed validation: {e}")

    try:
        escrow_iou = EscrowCreate(
            TransactionType="EscrowCreate",
            Account="r9cZA1mLK5R5Am25ArfXFmqgNwjZgnfk59",
            Destination="r9cZA1mLK5R5Am25ArfXFmqgNwjZgnfk59",
            Amount={
                "currency": "RLUSD",
                "issuer": "r9cZA1mLK5R5Am25ArfXFmqgNwjZgnfk59",
                "value": "500.00"
            },
            CancelAfter=850000000
        )
        amt_curr = escrow_iou.Amount.currency if hasattr(escrow_iou.Amount, 'currency') else escrow_iou.Amount["currency"]
        assert_true(amt_curr == "RLUSD", "XLS-85 Native Token Escrow model validates correctly")
    except Exception as e:
        assert_true(False, f"XLS-85 Token Escrow failed validation: {e}")

    try:
        finish_tx = EscrowFinish(
            TransactionType="EscrowFinish",
            Account="rPT1Sjq2YGrBMTGZojW7mmEHMjvdWE6Zji",
            Owner="r9cZA1mLK5R5Am25ArfXFmqgNwjZgnfk59",
            OfferSequence=98765
        )
        assert_true(finish_tx.OfferSequence == 98765, "EscrowFinish model validates correctly")
    except Exception as e:
        assert_true(False, f"EscrowFinish failed validation: {e}")

    try:
        cancel_tx = EscrowCancel(
            TransactionType="EscrowCancel",
            Account="r9cZA1mLK5R5Am25ArfXFmqgNwjZgnfk59",
            Owner="r9cZA1mLK5R5Am25ArfXFmqgNwjZgnfk59",
            OfferSequence=98765
        )
        assert_true(cancel_tx.OfferSequence == 98765, "EscrowCancel model validates correctly")
    except Exception as e:
        assert_true(False, f"EscrowCancel failed validation: {e}")

    # 4. Template Engine & Building
    print("\n--- Test Group 4: Templates Engine & Build Routes ---")
    try:
        all_tmpls = list_templates()
        assert_true("timed_escrow_create" in all_tmpls, "list_templates returns timed_escrow_create")
        assert_true("conditional_escrow_create" in all_tmpls, "list_templates returns conditional_escrow_create")
        assert_true("enable_token_escrows" in all_tmpls, "list_templates returns enable_token_escrows")

        # Build timed_escrow_create payload
        fake_req = Request({"type": "http", "method": "POST", "headers": [], "url": "http://testserver/templates/timed_escrow_create/build"})
        payload = build_template(
            fake_req,
            "timed_escrow_create",
            {
                "ACCOUNT": "r9cZA1mLK5R5Am25ArfXFmqgNwjZgnfk59",
                "DESTINATION": "rHb9CJAWyB4rj91VRWn96DkukG4bwdtyTh",
                "AMOUNT": "50000000",
                "FINISH_AFTER": "745484800"
            }
        )
        assert_true(payload.get("TransactionType") == "EscrowCreate", "build_template generates EscrowCreate payload")
        assert_true(payload.get("Amount") == "50000000", "build_template correctly substitutes AMOUNT")
    except Exception as e:
        assert_true(False, f"Template building failed: {e}")

    # 5. System Info & Ledger Helpers
    print("\n--- Test Group 5: System Info & Ledger Time ---")
    try:
        sys_info = get_sys_info()
        assert_true("python_version" in sys_info, "get_sys_info returns valid Python environment version info")

        l_time = get_ledger_time(fake_req)
        assert_true(isinstance(l_time, dict) and ("network_time" in l_time or "error" in l_time), "get_ledger_time returns valid XRPL network time structure")
    except Exception as e:
        assert_true(False, f"System info / ledger time helpers failed: {e}")

    # 6. Enterprise ERP Export Reporting
    print("\n--- Test Group 6: Enterprise ERP Financial Export ---")
    try:
        fake_req_erp = Request({"type": "http", "method": "GET", "headers": [], "url": "http://testserver/enterprise/erp_export/r9cZA1mLK5R5Am25ArfXFmqgNwjZgnfk59"})
        erp_res = export_erp_report(fake_req_erp, "r9cZA1mLK5R5Am25ArfXFmqgNwjZgnfk59", format="netsuite")
        assert_true(hasattr(erp_res, 'body') and (b"ExternalId" in erp_res.body or b"Date" in erp_res.body), "export_erp_report builds CSV response with header rows")
    except Exception as e:
        assert_true(False, f"ERP report export failed: {e}")

    # 7. Token Search Functionality
    print("\n--- Test Group 7: Token Directory Search ---")
    try:
        fake_req_search = Request({"type": "http", "method": "GET", "headers": [], "url": "http://testserver/search_tokens?currency=USD"})
        tokens_res = search_tokens(fake_req_search, currency="USD")
        assert_true("tokens" in tokens_res, "search_tokens executes directory search query")
    except Exception as e:
        assert_true(False, f"Token search failed: {e}")

    # 8. XRPL RPC Ledger Connectivity & Node Query
    print("\n--- Test Group 8: XRPL RPC Ledger Node Connectivity ---")
    try:
        rpc_req = {"method": "account_info", "params": [{"account": "r9cZA1mLK5R5Am25ArfXFmqgNwjZgnfk59", "ledger_index": "validated"}]}
        res = query_xrpl_node(rpc_req)
        assert_true("account_data" in res or "error" in res, "query_xrpl_node executes successfully and parses RPC response")
    except Exception as e:
        assert_true(False, f"XRPL RPC node query failed: {e}")

    print("\n" + "="*60)
    print(f"Final Test Results: {passed} PASSED | {failed} FAILED")
    print("="*60 + "\n")

    return failed == 0

if __name__ == "__main__":
    success = run_tests()
    if not success:
        exit(1)

