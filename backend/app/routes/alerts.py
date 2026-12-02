from fastapi import APIRouter, BackgroundTasks

from app.schemas.alert import AlertmanagerWebhook
from app.services.investigation import investigate_pod
from app.services.notifications.slack import send_slack_notification
from app.services.ai.diagnosis import IncidentDiagnosis


router = APIRouter()


def run_pod_investigation(
    pod_name: str,
    namespace: str,
    alert_name: str,
    severity: str,
):
    """
    Investigate a Kubernetes incident and notify Slack.
    """

    print("\n========== OPSPILOT INVESTIGATION STARTED ==========")

    result = None
    diagnosis = None
    investigation_error = None

    try:
        # 1. Investigate the Kubernetes Pod and collect evidence
        result = investigate_pod(
            pod_name=pod_name,
            namespace=namespace,
        )

        print("\n========== INVESTIGATION RESULT ==========")
        print(result)
        print("===========================================")

        # 2. Extract AI diagnosis if available
        ai_result = result.get("ai_diagnosis", {})

        if isinstance(ai_result, dict) and ai_result.get("status") != "failed":
            try:
                diagnosis = IncidentDiagnosis.model_validate(ai_result)
            except Exception as error:
                investigation_error = f"AI diagnosis validation failed: {error}"
                print(investigation_error)

        elif isinstance(ai_result, dict) and ai_result.get("status") == "failed":
            investigation_error = ai_result.get(
                "error",
                "AI diagnosis failed.",
            )

        # 3. Send the incident report to Slack
        print("\nSending incident report to Slack...")

        send_slack_notification(
            alert_name=alert_name,
            severity=severity,
            pod_name=pod_name,
            namespace=namespace,
            diagnosis=diagnosis,
            investigation_error=investigation_error,
        )

    except Exception as error:
        investigation_error = str(error)

        print(
            f"Investigation failed for Pod {pod_name}: "
            f"{error}"
        )

        # Notify Slack even if investigation fails
        send_slack_notification(
            alert_name=alert_name,
            severity=severity,
            pod_name=pod_name,
            namespace=namespace,
            investigation_error=investigation_error,
        )

    print("\n========== INVESTIGATION FINISHED ==========\n")


@router.post("/webhook/alerts")
async def receive_alert(
    payload: AlertmanagerWebhook,
    background_tasks: BackgroundTasks,
):
    print("\n========== OPSPILOT RECEIVED ALERT ==========")

    print(f"Overall status: {payload.status}")
    print(f"Receiver: {payload.receiver}")

    investigations_queued = 0
    skipped_alerts = 0

    for alert in payload.alerts:

        alert_name = alert.labels.get("alertname", "Unknown Alert")
        severity = alert.labels.get("severity", "unknown")
        alert_status = alert.status

        pod_name = alert.labels.get("pod")
        namespace = alert.labels.get("namespace", "default")

        print("--------------------------------------------")
        print(f"Alert name: {alert_name}")
        print(f"Severity: {severity}")
        print(f"Alert status: {alert_status}")
        print(f"Pod: {pod_name}")
        print(f"Namespace: {namespace}")
        print(f"Summary: {alert.annotations.get('summary')}")

        # Investigate only firing alerts
        if alert_status != "firing":
            print("Skipping investigation: alert is not firing.")
            skipped_alerts += 1
            continue

        # Pod-level investigation requires a Pod name
        if not pod_name:
            print("Skipping investigation: alert has no Pod name.")
            skipped_alerts += 1
            continue

        # Schedule investigation and Slack notification
        background_tasks.add_task(
            run_pod_investigation,
            pod_name,
            namespace,
            alert_name,
            severity,
        )

        investigations_queued += 1

        print(f"Investigation queued for Pod: {pod_name}")

    print("============================================\n")

    return {
        "message": "Alert received successfully",
        "status": payload.status,
        "alerts_received": len(payload.alerts),
        "investigations_queued": investigations_queued,
        "alerts_skipped": skipped_alerts,
    }
