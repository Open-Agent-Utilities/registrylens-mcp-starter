# RegistryLens MCP Starter (v2.0.0)

Pre-payment KYB and counterparty firewall over Web, REST, and keyless Streamable HTTP MCP.

Verify vendors and counterparties before paying an invoice: RDAP age and lifecycle, DNS/SPF/DMARC/TLS, Wayback continuity, live EU/XI VAT via VIES, offline IBAN mod-97 validation, OFAC/UK/EU sanctions screening, and Ed25519 signed receipts.

- **Website:** https://global-transit-authority.org
- **Live MCP Endpoint (Streamable HTTP, 2025-03-26):** `https://global-transit-authority.org/mcp`
- **Docs:** https://global-transit-authority.org/docs
- **Keyless Trial:** 15 free MCP calls per IP per UTC day (no API key required)
- **Pricing:** Free (EUR 0, 15 keyless MCP calls/IP/UTC-day) | Starter EUR 39/mo | Builder EUR 99/mo | Pro EUR 249/mo

## 1. Claude Code (Keyless)

```bash
claude mcp add --transport http registrylens https://global-transit-authority.org/mcp
```

## 2. Cursor (`.cursor/mcp.json`)

This repository includes a working [`.cursor/mcp.json`](.cursor/mcp.json):

```json
{
  "mcpServers": {
    "registrylens": {
      "url": "https://global-transit-authority.org/mcp"
    }
  }
}
```

## 3. Python (`httpx`)

Install `httpx` and run [`example.py`](example.py) against the live keyless endpoint:

```bash
pip install httpx
python example.py
```

Optional: set `OPEN_AGENTS_API_KEY` in your environment to use a paid or self-serve Bearer key for higher limits and account-scoped tools.

## 4. n8n Workflow (Ready to Import)

Import [`n8n/registrylens-pre-payment-slack-gate.json`](n8n/registrylens-pre-payment-slack-gate.json) into n8n (**Workflows -> Import from File**) to run a multi-branch AP payment firewall:

1. **Invoice Intake:** Accepts live ERP/AP requests via `POST /webhook/ap-invoice-gate` or runs immediately with the built-in 1-click sample invoice trigger.
2. **Counterparty Check + Ed25519 Pinned-Key Verification:** Normalizes and validates invoice fields, calls `POST https://global-transit-authority.org/v1/counterparty/verify` (using a free self-serve or paid Bearer key), then verifies the returned signed receipt at `POST https://global-transit-authority.org/v1/receipts/verify` (keyless) and enforces `data.valid === true` and `data.issuer_key_pinned === true`.
3. **ALLOW / REVIEW / BLOCK Routing:** Routes verified verdicts to dedicated Slack channels (`#ap-approvals`, `#finance-review`, `#security-alerts`) and returns HTTP 200, 202, or 403 JSON to the calling webhook. Unknown verdicts fall back to REVIEW so nothing auto-approves.
4. **Audit Log & Fail-Closed Error Path:** Appends every verified decision to Google Sheets (`AuditLog` tab) and routes malformed payloads, API errors, or unpinned receipts to a fail-closed Slack alert and HTTP 502 response.

## Verified Live Output (2026-12-20)

Captured live from `rl_verify_counterparty` via `python example.py` (full payload in [`sample_output.json`](sample_output.json)):

```json
{
  "verdict": "ALLOW",
  "risk_score": 0,
  "confidence": "high",
  "observed_utc": "2026-12-20T10:16:19+00:00",
  "ruleset_version": "2.0.0",
  "reason_codes": [],
  "signed_receipt": {
    "receipt_id": "rcpt_6b0190e6c6e5c9c4aab2b745",
    "alg": "Ed25519"
  }
}
```

## Available Tools (v2.0.0)

- **Keyless (no API key required):** `rl_verify_counterparty`, `rl_verify_receipt`, `rl_sanctions_check`, `rl_vat_iban_check`, `rl_website_trust`, `rl_website_trust_compare`
- **Authenticated (Bearer API key):** `rl_account_status`

## Files

- `.cursor/mcp.json` - Cursor Streamable HTTP MCP configuration
- `example.py` - Minimal Python `httpx` client for `https://global-transit-authority.org/mcp`
- `sample_output.json` - Full live JSON response captured on 2026-12-20
- `n8n/registrylens-pre-payment-slack-gate.json` - Ready-to-import n8n multi-branch AP payment firewall workflow
