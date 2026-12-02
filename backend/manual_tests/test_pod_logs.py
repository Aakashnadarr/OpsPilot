from app.services.kubernetes.logs import get_pod_logs

pod_name = "opspilot-demo-575d558bc4-cpsxh"

result = get_pod_logs(pod_name)

print("\n========== POD LOG INVESTIGATION ==========")

if "error" in result:
    print("Error:", result["error"])
else:
    print("Pod:", result["pod_name"])
    print("Namespace:", result["namespace"])
    print("\nContainer logs:")
    print(result["logs"])
