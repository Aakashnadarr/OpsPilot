
from app.services.kubernetes.client import initialize_kubernetes_clients


def get_pod_details(pod_name: str, namespace: str = "default"):
    """
    Retrieve detailed information about a Kubernetes Pod.
    """

    core_v1, _ = initialize_kubernetes_clients()

    try:
        pod = core_v1.read_namespaced_pod(
            name=pod_name,
            namespace=namespace
        )

        containers = []

        for container in pod.status.container_statuses or []:
            state = container.state

            container_info = {
                "name": container.name,
                "restart_count": container.restart_count,
                "ready": container.ready,
                "state": "unknown",
                "reason": None
            }

            if state.running:
                container_info["state"] = "running"

            elif state.waiting:
                container_info["state"] = "waiting"
                container_info["reason"] = state.waiting.reason

            elif state.terminated:
                container_info["state"] = "terminated"
                container_info["reason"] = state.terminated.reason

            containers.append(container_info)

        return {
            "pod_name": pod.metadata.name,
            "namespace": pod.metadata.namespace,
            "phase": pod.status.phase,
            "pod_ip": pod.status.pod_ip,
            "node_name": pod.spec.node_name,
            "containers": containers
        }

    except Exception as error:
        return {
            "error": str(error),
            "pod_name": pod_name,
            "namespace": namespace
        }
