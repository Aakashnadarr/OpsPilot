
from kubernetes import client, config
from kubernetes.config.config_exception import ConfigException


def initialize_kubernetes_clients():
    """
    Initialize Kubernetes API clients.

    When running inside Kubernetes, use the Pod's
    ServiceAccount credentials.

    When running locally, use the user's kubeconfig.
    """

    try:
        config.load_incluster_config()
        print("Connected using in-cluster Kubernetes configuration.")

    except ConfigException:
        config.load_kube_config()
        print("Connected using local kubeconfig.")

    core_v1 = client.CoreV1Api()
    apps_v1 = client.AppsV1Api()

    return core_v1, apps_v1
