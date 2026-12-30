# Retry policy for the payment gateway

Gateway timeouts are ambiguous: the charge may or may not have gone through. We retry only
idempotent calls, with exponential backoff (1s, 2s, 4s) and jitter, up to 3 attempts.
After the third failure the payment moves to PENDING_REVIEW and a reconciliation job checks the
gateway status before anything is retried by hand. Never retry a non-idempotent call.
