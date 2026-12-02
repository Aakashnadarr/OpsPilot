
from app.services.kubernetes.pods import get_pod_details
from app.services.kubernetes.logs import get_pod_logs
from app.services.kubernetes.events import get_pod_events

from app.services.prometheus.metrics import (
    get_pod_cpu_usage,
    get_pod_memory_usage,
    get_pod_restart_count,
)

from app.services.ai.diagnosis import diagnose_incident


def investigate_pod(
    pod_name: str,
    namespace: str = "default",
    container_name: str = None,
    tail_lines: int = 100,
):
    """
    Investigate a Kubernetes Pod and use AI to diagnose incidents.

    Collects:
    1. Pod details
    2. Container logs
    3. Kubernetes events
    4. Prometheus metrics
    5. AI root cause diagnosis
    """

    print(f"\n========== OPSPILOT INVESTIGATION STARTED ==========")
    print(f"Investigating Pod: {pod_name}")
    print(f"Namespace: {namespace}")

    # --------------------------------------------------
    # 1. Collect Kubernetes Pod details
    # --------------------------------------------------

    print("\n[1/5] Collecting Pod details...")

    pod_details = get_pod_details(
        pod_name=pod_name,
        namespace=namespace,
    )

    # --------------------------------------------------
    # 2. Collect container logs
    # --------------------------------------------------

    print("\n[2/5] Collecting container logs...")

    pod_logs = get_pod_logs(
        pod_name=pod_name,
        namespace=namespace,
        container_name=container_name,
        tail_lines=tail_lines,
    )

    # --------------------------------------------------
    # 3. Collect Kubernetes events
    # --------------------------------------------------

    print("\n[3/5] Collecting Kubernetes events...")

    pod_events = get_pod_events(
        pod_name=pod_name,
        namespace=namespace,
    )

    # --------------------------------------------------
    # 4. Collect Prometheus metrics
    # --------------------------------------------------

    print("\n[4/5] Collecting Prometheus metrics...")

    cpu_usage = get_pod_cpu_usage(pod_name, namespace)
    memory_usage = get_pod_memory_usage(pod_name, namespace)
    restart_count = get_pod_restart_count(pod_name, namespace)

    metrics = {
        "cpu_usage_cores": cpu_usage,
        "memory_usage_bytes": memory_usage,
        "restart_count": restart_count,
    }

    # --------------------------------------------------
    # 5. Combine all collected evidence
    # --------------------------------------------------

    investigation_result = {
        "pod_name": pod_name,
        "namespace": namespace,
        "pod_details": pod_details,
        "logs": pod_logs,
        "events": pod_events,
        "metrics": metrics,
    }

    print("\nEvidence collection completed successfully.")

    # --------------------------------------------------
    # 6. AI-powered root cause diagnosis
    # --------------------------------------------------

    print("\n[5/5] Sending evidence to Qwen AI...")

    try:
        diagnosis = diagnose_incident(investigation_result)

        investigation_result["ai_diagnosis"] = diagnosis.model_dump()

        print("\nAI diagnosis completed successfully.")

        print("\n========== AI DIAGNOSIS ==========")
        print("Incident:", diagnosis.incident_summary)
        print("Probable root cause:", diagnosis.probable_root_cause)
        print("Confidence:", diagnosis.confidence, "%")

        print("\nRecommended actions:")

        for index, action in enumerate(
            diagnosis.recommended_actions,
            start=1,
        ):
            print(f"{index}. {action.action}")
            print(f"   Risk: {action.risk}")
            print(f"   Requires approval: {action.requires_approval}")

        print("=================================")

    except Exception as error:
        print(f"\nAI diagnosis failed: {error}")

        investigation_result["ai_diagnosis"] = {
            "status": "failed",
            "error": str(error),
        }

    print("\n========== INVESTIGATION FINISHED ==========\n")

    return investigation_result
