
from app.services.kubernetes.client import initialize_kubernetes_clients


def get_pod_events(pod_name: str, namespace: str = "default"):
    """
    Retrieve Kubernetes events associated with a Pod.
    """

    core_v1, _ = initialize_kubernetes_clients()

    try:
        events = core_v1.list_namespaced_event(
            namespace=namespace,
            field_selector=f"involvedObject.name={pod_name}"
        )

        results = []

        for event in events.items:
            results.append({
                "type": event.type,
                "reason": event.reason,
                "message": event.message,
                "count": event.count,
                "first_timestamp": str(event.first_timestamp),
                "last_timestamp": str(event.last_timestamp)
            })

        return {
            "pod_name": pod_name,
            "namespace": namespace,
            "events": results
        }

    except Exception as error:
        return {
            "error": str(error),
            "pod_name": pod_name,
            "namespace": namespace
        }
