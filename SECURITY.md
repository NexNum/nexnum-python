# Security Policy

## Reporting a Vulnerability

Do **not** open a public GitHub issue for security vulnerabilities.
Email **support@nx1.in** or contact **@NexNumSupport** on Telegram with reproduction details.

## Secret Handling Best Practices

- Never hardcode `NEXNUM_API_KEY` or `NEXNUM_WEBHOOK_SECRET` in source control.
- Rotate API keys and webhook signing secrets in `Settings -> Developers` immediately if exposed.
- Always verify `X-NexNum-Signature` (`t=<unix>,v1=<hex>`) over the **raw unparsed HTTP body** using `verify_webhook_signature` (constant-time `hmac.compare_digest` + 300s replay drift tolerance).
- Deduplicate retried deliveries using the `X-NexNum-Delivery-ID` header.
