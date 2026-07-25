# 🛡️ Boundless Vault: Feature Guide & Protocol Standards

Welcome to your self-custodial escrow platform for the XRP Ledger! This guide explains all the powerful features at your fingertips and explicitly maps them to their underlying **XRP Ledger (XRPL) XLS Standards & Protocols**.

## What is "Self-Custodial Escrow"?

*   **Self-Custodial**: You are always in 100% control of your funds. Your private keys or seed phrase are never sent to our server or stored in your browser. All transactions are securely signed on your device via Xaman (formerly XUMM) PKCE authentication.
*   **Escrow**: A financial arrangement where the **XRP Ledger consensus protocol itself** acts as the decentralized, automated, and trustless escrow agent.

---

## 📜 Standard Mapping Overview

| Feature | XRPL Standard / Protocol | Key Ledger Entries / Transaction Types |
| :--- | :--- | :--- |
| **XRP Escrows** | Core XRPL Protocol | `EscrowCreate`, `EscrowFinish`, `EscrowCancel` |
| **Token-Enabled Escrows** | **XLS-85** (Token Escrows) | `EscrowCreate` with IOU Amount & Flag `18` (`asfAllowTrustLineLocking`) |
| **Batch Drops & Multi-Tx** | **XLS-56** (Batch Transactions) | `Batch` container carrying up to 8 inner transactions |
| **Conditional Escrows** | **RFC 7748 / Crypto-Conditions** | `PREIMAGE-SHA-256` Condition & Fulfillment pairs |
| **Multisig Vaults** | Core XRPL Multi-Signing | `SignerListSet` & Multi-signature payload aggregation |
| **Trustlines & IOUs** | Core XRPL TrustSet Protocol | `TrustSet`, `Payment` |
| **Wallet Sign-In** | Xaman / XUMM Payload API | `SignIn` pseudo-transaction |

---

## ✨ Core Features & Technical Standards

### 1. Secure Wallet Connection
* **Protocol Standard:** Xaman Payload API & OAuth PKCE.
* **How it works:** Generates a unique `SignIn` payload. Scanning the QR code grants read-only public account state access while keeping private keys isolated inside your Xaman hardware/secure enclave.

### 2. The Escrow & Transaction Builder

*   **Timed Escrow** `[Native XRPL Escrow & XLS-85]`
    * Lock up native XRP or issued IOUs/tokens that automatically become claimable after a specified ledger timestamp (`FinishAfter`) or refundable after expiration (`CancelAfter`).
*   **Conditional Escrow** `[Crypto-Conditions RFC / PREIMAGE-SHA-256]`
    * Lock up assets that can only be unlocked if the recipient presents a hex-encoded preimage ("fulfillment") matching an on-ledger SHA-256 hash condition.
*   **Token-Enabled Escrows** `[XLS-85 Protocol Standard]`
    * Enable on-ledger time and condition locks for custom trustline tokens (e.g. RLUSD, community tokens). Includes automated checking of `asfAllowTrustLineLocking` (Flag 18) on issuer accounts.
*   **Batch Drop Tool** `[XLS-56 Batch Transactions]`
    * Airdrop tokens or execute multiple escrow creations in a single atomic batch payload (up to 8 inner transactions per ledger batch).
*   **Account Setup & Trustlines** `[Core XRPL TrustSet]`
    * Create and adjust trustline limits (`TrustSet`) to allow receiving third-party IOUs.

### 3. Smart, User-Friendly Forms

*   **Real-time Base58 Checksum Validation:** Instant validation of XRPL `r-addresses` using official Base58 decoding algorithms.
*   **Address History & Token Picker:** Auto-queries account trustlines via `account_lines` RPC and populates token currency/issuer fields.
*   **Live Trustline Pre-flight Checker:** Verifies that a target recipient account has an existing trustline before allowing token escrow or payment execution.

### 4. Interactive Dashboard

*   **Ledger Scanner:** Scans active account objects (`account_objects`) for type `Escrow`.
*   **Countdown & Lifecycle Timers:** Computes real-time release (`FinishAfter`) and expiration (`CancelAfter`) windows relative to XRPL epoch time (offset by 946,684,800 seconds).
*   **One-Click Actions:** Generates instant `EscrowFinish` or `EscrowCancel` payloads for immediate signature in Xaman.

### 5. Advanced Tools for Power Users

*   **Crypto Generator** `[Crypto-Conditions]`
    * Generates cryptographically secure `Condition` (SHA-256 digest) and `Fulfillment` (32-byte secret preimage) pairs client-side in WebAssembly/JS.
*   **Auto-Sweep Vault** `[L2 Time-Locking]`
    * An off-chain fallback tool for time-locking tokens using burner wallets and scheduled sweep execution prior to mainnet XLS-85 activation.
*   **Meme Lockup & Crowd-HODL** `[XLS-85 & Multi-Signing]`
    * Shared community pools and individual time-locked vaults with live leaderboards and multisig co-signing flows.
*   **Enterprise ERP Export:** Export formatted financial journal entries (NetSuite, QuickBooks, Xero) directly from ledger history.

---

This platform gives you the tools to leverage the advanced standards of the XRP Ledger with institutional transparency and complete self-custody.
