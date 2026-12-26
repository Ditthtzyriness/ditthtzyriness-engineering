# Threat Model

## System and purpose

## Scope and authorization (required before active testing)
- In-scope assets:
- Explicitly out-of-scope assets:
- Authorization basis:

## Assets and data classification
| Asset / data class | Sensitivity | Owner | Storage / flow |
|---|---|---|---|

## Entry points and trust boundaries
- HTTP/RPC/webhook endpoints:
- Background jobs / queues:
- File uploads / parsers:
- External third-party integrations and secret holders:

## Actors and assumed capabilities
| Actor (anonymous, auth user, tenant admin, malicious tenant, supply chain) | Capability | Goal |
|---|---|---|

## Threat scenarios (STRIDE + business abuse)
| ID | Threat scenario | Preconditions | Impact | Existing control (verified in code?) | Proposed mitigation | Residual risk |
|---|---|---|---|---|---|---|

## Business logic abuse cases
(e.g. coupon reuse race, price tampering, webhook replay, negative-quantity refund)

## Validation plan (synthetic accounts and data only)
| Scenario | Safe test method | Expected secure behavior | Owner |
|---|---|---|---|

## Assumptions and exclusions

## Residual risks and acceptance owner
