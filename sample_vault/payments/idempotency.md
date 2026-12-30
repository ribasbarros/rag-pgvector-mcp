# Idempotency in payment APIs

A payment request that is retried must never charge the customer twice. The client sends an
`Idempotency-Key` header with a unique value per intended charge. The server stores the key together
with the request fingerprint and the response. If the same key arrives again, the server returns the
stored response instead of running the charge a second time.

Rules we follow:
- The key is unique per business operation, not per HTTP attempt.
- The key and the result are written in the same database transaction as the charge.
- A key reused with a different payload returns 422, never a silent success.
- Keys expire after 24 hours.
