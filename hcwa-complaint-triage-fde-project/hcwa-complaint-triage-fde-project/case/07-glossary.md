# 07 Glossary
| Term | Meaning |
|---|---|
| P1, P2, P3 | Urgency classes. P1 is serious and has a fixed clock. |
| Triage | Deciding what a complaint is and how urgent it is. |
| Work order | A job record in FieldFlow that sends a crew. |
| Idempotency key | A unique key sent with a write, so repeating the request cannot create a duplicate. |
| Reconciliation | A scheduled comparison of what your system thinks happened with what the client's system shows. |
| Outbox | Saving a write request in your own system first, then sending it separately. |
| Backoff with jitter | Retrying after growing, slightly random delays. |
| Dead-letter list | A separate list for requests that failed several times, kept for a person to review. |
| Webhook | A message one system sends to another when something happens. |
| Masking | Replacing personal details with placeholders such as PERSON_1 or PHONE_1 before analysis. |
| Recall | Of the cases that truly are X, the share found as X. |
| Precision | Of the cases labelled X, the share that truly are X. |
| Baseline | The measured starting point before the project. |
| Median | The middle value. It is not distorted by a few extreme cases. |
| TCO | Total cost of ownership: all costs of running something over a period. |
| ADR / decision record | A short document that records what was decided, by whom, and why. |
