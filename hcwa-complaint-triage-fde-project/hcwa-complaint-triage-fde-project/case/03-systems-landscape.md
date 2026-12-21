# 03 Systems landscape
> **Fictional case.** Harbor City Water Authority, its people, systems, numbers and data are invented for this course. Do not use real customer data or real credentials anywhere in this project.

| System | What it does | Owner | Vendor and contract | Version and last update | Notes |
|---|---|---|---|---|---|
| AquaBill | Billing and customer master (names, addresses, meters) | Samir Aziz, Finance Director | Aqualink Systems; contract ends September 2027 | Version 7.2 (older); last patched 16 months ago | Test gateway and a read-only live gateway exist. Slow in the morning. |
| FieldFlow | Work orders and crew scheduling | Omar Haddad, COO | FieldFlow Inc.; selected last year, 3-year contract | Version 3.4 (current); updated 2 months ago | Has an API. Does not support idempotency keys. COO wants it to succeed. |
| ServiceDesk Cloud | Call centre system; the record of every complaint | Dina Farouk, Head of Customer Service | Cloud vendor; contract to December 2027 | Current; updated monthly | Sends a webhook for each new complaint. Delivery can repeat. |
| AssetMap (GIS) | Pipes, valves and manholes on a map | Hassan Mansour, Head of Network Operations | In-house with a mapping vendor | Version 5; last updated 9 months ago | Nightly file export only. Officially the source of truth for asset locations. |
| WhatsApp gateway | Receives WhatsApp complaints | Dina Farouk | Messaging vendor | Current | Arabic is stored correctly. |
| SMS gateway | Sends status texts to residents | IT | Telecom partner | Current | Used after closing a complaint. |
| Data warehouse | Reports | IT (Nadia Rahim) | In-house | Refreshes nightly | Board reports come from here. |
| Gulf Cloud | HCWA's existing cloud provider | IT (Nadia Rahim) | Contract renewed in 2025 | Has an in-country region | Extension through change request, about 2 weeks. |

## AI tools HCWA already has
| Tool | Owner | Who has it | What is allowed |
|---|---|---|---|
| Microsoft 365 Copilot | IT | 150 managers | Internal drafts only. No customer data. |
| Public chatbots and translators | Nobody (not approved) | Anyone with a browser | Forbidden for customer data by the Acceptable Use Policy. |
No other AI tool is approved.
