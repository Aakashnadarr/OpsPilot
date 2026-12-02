# OpsPilot

**AI-powered Kubernetes incident investigation, root cause diagnosis, and human-approved remediation.**

OpsPilot is a DevOps/SRE platform that combines Kubernetes monitoring, automated incident investigation, AI-assisted diagnosis, Slack notifications, and approval-gated remediation.

## Features

- **Monitoring:** Prometheus metrics and Grafana dashboards.
- **Alerting:** Alertmanager sends alerts to the OpsPilot backend.
- **Automated investigation:** Collects Pod details, logs, Kubernetes events, and Prometheus metrics.
- **AI diagnosis:** Uses an OpenAI-compatible API to analyze incident evidence.
- **Slack notifications:** Sends incident summaries and diagnosis information.
- **Human-approved remediation:** Supports approval and rejection of remediation proposals.
- **Controlled remediation:** Restart or scale the `opspilot-demo` Deployment.
- **Audit trail:** Records proposal creation, approval, rejection, and execution.

## Architecture

```mermaid
flowchart TD
    A[Kubernetes Workloads] --> B[Prometheus]
    B --> C[Alertmanager]
    C --> D[OpsPilot Backend]
    D --> E[Investigation Engine]
    E --> F[Pod Details and Logs]
    E --> G[Kubernetes Events]
    E --> H[Prometheus Metrics]
    F --> I[Evidence Collection]
    G --> I
    H --> I
    I --> J[AI Diagnosis API]
    J --> K[Incident Diagnosis]
    K --> L[Slack Notification]
    K --> M[Remediation Proposal]
    M --> N{Human Approval}
    N -->|Approved| O[Kubernetes Action]
    N -->|Rejected| P[Record Rejection]
    O --> Q[Audit Trail]
    P --> Q