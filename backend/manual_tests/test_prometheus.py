
from app.services.prometheus.metrics import (
    get_pod_cpu_usage,
    get_pod_memory_usage,
    get_pod_restart_count
)

pod_name = "opspilot-demo-575d558bc4-cpsxh"
namespace = "default"


print("\n========== PROMETHEUS METRICS TEST ==========")

# 1. CPU usage
print("\nCPU USAGE:")
cpu = get_pod_cpu_usage(pod_name, namespace)
print(cpu)

# 2. Memory usage
print("\nMEMORY USAGE:")
memory = get_pod_memory_usage(pod_name, namespace)
print(memory)

# 3. Restart count
print("\nPOD RESTART COUNT:")
restarts = get_pod_restart_count(pod_name, namespace)
print(restarts)

print("\n============================================")
