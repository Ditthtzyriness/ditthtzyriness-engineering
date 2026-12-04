# Authorized Application Security Assessment

This playbook is for defensive security work and explicitly authorized testing.

## 1. Authorization and scope

Record:
- Asset owner and authorization reference.
- Exact domains, IP ranges, applications, APIs, and environments in scope.
- Excluded systems, accounts, and data.
- Permitted methods and intensity.
- Test window, rate limits, emergency contact, and stop conditions.
- Whether test accounts and synthetic data are available.

If scope or authorization is unclear, stop before active testing. Do not infer permission from public accessibility.

## 2. Reconnaissance and threat modeling

Map:
- Assets and sensitive data.
- Entry points and exposed interfaces.
- Trust boundaries and privileged operations.
- Authentication and authorization flows.
- Third-party integrations and secrets boundaries.
- Important business invariants.

For each threat, identify actor capability, preconditions, affected asset, impact, and existing controls.

## 3. Safe validation order

1. Source and configuration review.
2. Dependency and secret scanning using approved tools.
3. Passive endpoint and header inspection.
4. Tests against local or staging systems with test accounts.
5. Non-destructive validation of suspected weaknesses.
6. Minimal proof of impact within the agreed scope.

Do not access real customer records, alter production data, establish persistence, evade monitoring, or extract secrets to prove a finding.

## 4. OWASP-oriented review

Review relevant categories such as:
- Broken access control and object-level authorization.
- Authentication and session management failures.
- Injection and unsafe interpreter boundaries.
- Insecure design and missing abuse controls.
- Security misconfiguration.
- Vulnerable or untrusted components.
- Cryptographic failures and sensitive-data exposure.
- Integrity failures in software/data pipelines.
- Logging, alerting, and monitoring gaps.
- Server-side request forgery and unsafe outbound requests.

Use current authoritative references when a specific standard or vulnerability classification matters. Do not assume every application has every vulnerability class.

## 5. Risk rating

Rate findings using impact and exploitability, considering:
- Confidentiality, integrity, and availability.
- Privilege required and user interaction.
- Reachability and exposure.
- Data sensitivity and scope.
- Existing mitigations and realistic preconditions.

Use CVSS only when enough evidence exists to score it responsibly. Explain assumptions.

## 6. Report structure

Each finding should contain:
- Title and severity.
- Affected asset and component.
- Preconditions and scope.
- Safe reproduction steps.
- Minimal redacted evidence.
- Security and business impact.
- Root cause.
- Remediation guidance.
- Retest result and residual risk.

## 7. Remediation and retest

Prefer fixes that enforce the security invariant at the trusted server-side boundary. Add regression tests, review adjacent endpoints, and verify that the fix does not break legitimate flows. Close findings only after retest evidence is recorded.

## Stop conditions

Stop immediately if testing reaches an out-of-scope asset, exposes real sensitive data, causes unexpected service degradation, or behaves more destructively than authorized. Notify the owner through the agreed channel.
