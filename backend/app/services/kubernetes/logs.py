
from app.services.kubernetes.client import initialize_kubernetes_clients


def get_pod_logs(
    pod_name: str,
    namespace: str = "default",
    container_name: str = None,
    tail_lines: int = 100
):
    """
    Retrieve recent logs from a Kubernetes container.
    """

    core_v1, _ = initialize_kubernetes_clients()

    try:
        logs = core_v1.read_namespaced_pod_log(
            name=pod_name,
            namespace=namespace,
            container=container_name,
            tail_lines=tail_lines,
            timestamps=True
        )

        return {
            "pod_name": pod_name,
            "namespace": namespace,
            "logs": logs
        }

    except Exception as error:
        return {
            "error": str(error),
            "pod_name": pod_name,
            "namespace": namespace
        }
