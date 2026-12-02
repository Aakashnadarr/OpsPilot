from app.services.kubernetes.pods import get_pod_details

pod_name = "opspilot-demo-575d558bc4-cpsxh"

result = get_pod_details(pod_name)

print("\n========== POD INVESTIGATION RESULT ==========")

for key, value in result.items():
    print(f"{key}: {value}")
