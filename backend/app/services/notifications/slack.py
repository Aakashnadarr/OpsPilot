import os
import requests


def send_slack_notification(
    alert_name: str,
    severity: str,
    pod_name: str,
    namespace: str,
    diagnosis=None,
    investigation_error: str | None = None,
) -> bool:
    """
    Send a Kubernetes incident report to Slack.
    """

    webhook_url = os.getenv("SLACK_WEBHOOK_URL")

    if not webhook_url:
        print("Slack notification skipped: webhook is not configured.")
        return False

    if diagnosis:
        summary = diagnosis.incident_summary
        root_cause = diagnosis.probable_root_cause
        confidence = diagnosis.confidence

        evidence = diagnosis.evidence
        actions = diagnosis.recommended_actions
        missing = diagnosis.missing_information

    else:
        summary = "Investigation completed without an AI diagnosis."
        root_cause = "Root cause could not be determined."
        confidence = 0
        evidence = []
        actions = []
        missing = []

    message = [
        "*OpsPilot — Kubernetes Incident Report*",
        "",
        f"*Alert:* {alert_name}",
        f"*Severity:* {severity.upper()}",
        f"*Pod:* `{pod_name}`",
        f"*Namespace:* `{namespace}`",
        "",
        "*Incident Summary*",
        summary,
        "",
        "*Probable Root Cause*",
        root_cause,
        f"*AI Confidence:* {confidence}%",
    ]

    if evidence:
        message.extend(["", "*Supporting Evidence*"])
        for item in evidence[:5]:
            message.append(
                f"• *{item.source}:* {item.observation}"
            )
            message.append(f"  _Significance:_ {item.significance}")

    if actions:
        message.extend(["", "*Recommended Actions*"])
        for item in actions[:5]:
            approval = (
                "Approval required"
                if item.requires_approval
                else "No approval flag"
            )
            message.append(
                f"• {item.action} "
                f"(Risk: {item.risk}, {approval})"
            )

    if missing:
        message.extend(["", "*Missing Information*"])
        for item in missing[:5]:
            message.append(f"• {item}")

    if investigation_error:
        message.extend([
            "",
            "*Investigation Error*",
            investigation_error[:500],
        ])

    payload = {"text": "\n".join(message)}

    try:
        response = requests.post(
            webhook_url,
            json=payload,
            timeout=10,
        )
        response.raise_for_status()

        print("Slack incident notification sent successfully.")
        return True

    except requests.RequestException as error:
        print(f"Slack notification failed: {error}")
        return False
