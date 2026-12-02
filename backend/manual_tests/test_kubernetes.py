from app.services.kubernetes.client import initialize_kubernetes_clients


core_v1, apps_v1 = initialize_kubernetes_clients()

print("\nConnected to Kubernetes successfully!")

print("\nAvailable namespaces:")

namespaces = core_v1.list_namespace()

for namespace in namespaces.items:
    print(f"- {namespace.metadata.name}")
