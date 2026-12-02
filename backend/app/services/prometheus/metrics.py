
import os

import requests


PROMETHEUS_URL = os.getenv(
    "PROMETHEUS_URL",
    "http://localhost:9090"
).rstrip("/")

def query_prometheus(promql: str):
    """
    Execute a PromQL query against Prometheus.
    """

    url = f"{PROMETHEUS_URL}/api/v1/query"

    try:
        response = requests.get(
            url,
            params={"query": promql},
            timeout=10
        )

        response.raise_for_status()

        result = response.json()

        if result.get("status") != "success":
            return {
                "error": "Prometheus query was unsuccessful",
                "details": result
            }

        return result["data"]["result"]

    except requests.RequestException as error:
        return {
            "error": str(error)
        }


def get_pod_cpu_usage(pod_name: str, namespace: str = "default"):
    """
    Retrieve CPU usage for a Kubernetes Pod.

    Result is measured in CPU cores.
    """

    query = (
        'sum(rate(container_cpu_usage_seconds_total{'
        f'namespace="{namespace}",'
        f'pod="{pod_name}",'
        'container!=""'
        '}[5m]))'
    )

    return query_prometheus(query)


def get_pod_memory_usage(pod_name: str, namespace: str = "default"):
    """
    Retrieve memory usage for a Kubernetes Pod.

    Result is measured in bytes.
    """

    query = (
        'sum(container_memory_working_set_bytes{'
        f'namespace="{namespace}",'
        f'pod="{pod_name}",'
        'container!=""'
        '})'
    )

    return query_prometheus(query)


def get_pod_restart_count(pod_name: str, namespace: str = "default"):
    """
    Retrieve total container restarts for a Kubernetes Pod.
    """

    query = (
        'sum(kube_pod_container_status_restarts_total{'
        f'namespace="{namespace}",'
        f'pod="{pod_name}"'
        '})'
    )

    return query_prometheus(query)
