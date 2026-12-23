# Power Platform Well-Architected & Responsible AI Review Checklist

Use this checklist during **Steps 2 and 3** of every architecture review.

## 1. Reliability
- [ ] Idempotency keys / correlation IDs prevent duplicate writes on retries.
- [ ] Transient fault handling (exponential backoff, circuit breakers) is defined for connectors and APIs.
- [ ] Failed-run recovery path exists (exception logging + manual retry/reprocess console or dead-letter queue).
- [ ] Graceful degradation behavior is specified when search, LLM, or downstream LOB systems are unavailable.
- [ ] Connector and Dataverse API throttling limits are accounted for.

## 2. Security
- [ ] Microsoft Entra ID SSO and Conditional Access protect all user entry points.
- [ ] Power Platform DLP policy isolates Business connectors and blocks unapproved HTTP/non-business connectors.
- [ ] Service-to-service integrations use Managed Identities, least-privilege service principals, and Azure Key Vault (no named user accounts or browser secrets).
- [ ] Authorization is enforced server-side (APIM, API guards, Dataverse row/column security roles)—never solely in client JavaScript/Power Fx.
- [ ] Telemetry is sanitized (allowlist logging, zero PII/tokens/secrets in Application Insights).

## 3. Operational Excellence
- [ ] Separate Dev, Test/UAT, and Production **Managed Environments** are defined; manual edits in Test/Prod are prohibited.
- [ ] Components are packaged as **Managed Solutions** using **Connection References** and **Environment Variables**.
- [ ] Automated CI/CD (Power Platform Pipelines or GitHub Actions with OIDC + `pac` CLI + Solution Checker) is specified.
- [ ] End-to-end **Correlation ID** spans UI/Agent → Flow/API → Dataverse → Application Insights.

## 4. Performance Efficiency
- [ ] Long-running workflows, approvals, and integrations run asynchronously.
- [ ] Knowledge retrieval uses indexed search (e.g., Azure AI Search) rather than live full-table scans on ITSM/ERP systems.
- [ ] Compute hosting is explicitly named and autoscaled (e.g., Azure Container Apps, App Service, Functions).
- [ ] Licensing, message/API capacity, and Dataverse log retention/archival policies are defined.

## 5. Experience Optimization
- [ ] Users are met in their primary workflow surface (e.g., Microsoft Teams, embedded Power Apps).
- [ ] UI meets accessibility standards (WCAG 2.1 AA / Fluent UI) and provides instant inline validation.
- [ ] Escalations and handoffs preserve full diagnostic context so users never repeat information.

## 6. Responsible AI (Required for Generative AI / Copilot Studio Workloads)
- [ ] **Fairness:** Standardized routing/scoring prompts and evaluation sets check for bias.
- [ ] **Reliability & Safety:** Azure AI Content Safety, grounded RAG citations, and confidence thresholds route uncertain cases to humans.
- [ ] **Privacy & Security:** ACL security trimming and Purview sensitivity labels prevent cross-user data leakage.
- [ ] **Inclusiveness:** Accessibility and multilingual support addressed.
- [ ] **Transparency:** Clear AI disclosure and clickable source citations.
- [ ] **Accountability:** Human-in-the-loop (maker-checker) gates on state-changing actions plus immutable audit logs.

