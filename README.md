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

Import [`n8n/registrylens-pre-payment-slack-gate.json`](n8n/registrylens-pre-payment-slack-gate.json) into n8n (**Workflows -> Import from File**) to run a pre-payment counterparty Slack gate:

1. Receives vendor domain, legal name, invoice amount, and optional VAT/IBAN via Webhook.
2. Calls `rl_verify_counterparty` on `https://global-transit-authority.org/mcp` (keyless trial works out of the box; 15 calls/IP/UTC-day).
3. Evaluates `verdict`, `risk_score`, and Ed25519 receipt ID, then routes Hold/Review or Clear verdicts to Slack.
4. For higher volume, mint a free Bearer key via `POST https://global-transit-authority.org/keys/self-serve` and add an `Authorization: Bearer YOUR_KEY` header in the HTTP Request node.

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
- `n8n/registrylens-pre-payment-slack-gate.json` - Ready-to-import n8n pre-payment Slack gate workflow
