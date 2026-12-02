
from app.services.kubernetes.pods import get_pod_details
from app.services.kubernetes.logs import get_pod_logs
from app.services.kubernetes.events import get_pod_events

from app.services.prometheus.metrics import (
    get_pod_cpu_usage,
    get_pod_memory_usage,
    get_pod_restart_count
)

from app.services.ai.diagnosis import diagnose_incident


def investigate_pod(
    pod_name: str,
    namespace: str = "default",
    container_name: str = None,
    tail_lines: int = 100
):
    """
    Collect Kubernetes evidence and generate an AI diagnosis.
    """

    print(f"\nStarting investigation for Pod: {pod_name}")

    # 1. Collect Pod details
    pod_details = get_pod_details(
        pod_name=pod_name,
        namespace=namespace
    )

    # 2. Collect container logs
    pod_logs = get_pod_logs(
        pod_name=pod_name,
        namespace=namespace,
        container_name=container_name,
        tail_lines=tail_lines
    )

    # 3. Collect Kubernetes events
    pod_events = get_pod_events(
        pod_name=pod_name,
        namespace=namespace
    )

    # 4. Collect Prometheus metrics
    cpu_usage = get_pod_cpu_usage(pod_name, namespace)
    memory_usage = get_pod_memory_usage(pod_name, namespace)
    restart_count = get_pod_restart_count(pod_name, namespace)

    metrics = {
        "cpu_usage_cores": cpu_usage,
        "memory_usage_bytes": memory_usage,
        "restart_count": restart_count
    }

    # 5. Combine all investigation evidence
    investigation_result = {
        "pod_name": pod_name,
        "namespace": namespace,
        "pod_details": pod_details,
        "logs": pod_logs,
        "events": pod_events,
        "metrics": metrics
    }

    print(f"Evidence collection completed for Pod: {pod_name}")

    # 6. Generate AI diagnosis
    try:
        print("Sending investigation evidence to AI...")

        diagnosis = diagnose_incident(investigation_result)

        investigation_result["ai_diagnosis"] = diagnosis.model_dump()

        print("AI diagnosis completed successfully.")

    except Exception as error:
        print(f"AI diagnosis failed: {error}")

        investigation_result["ai_diagnosis"] = {
            "status": "failed",
            "error": str(error)
        }

    print(f"Investigation completed for Pod: {pod_name}")

    return investigation_result
