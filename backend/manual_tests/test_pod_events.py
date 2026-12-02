from app.services.kubernetes.events import get_pod_events

pod_name = "opspilot-demo-575d558bc4-cpsxh"

result = get_pod_events(pod_name)

print("\n========== POD EVENT INVESTIGATION ==========")

if "error" in result:
    print("Error:", result["error"])

elif not result["events"]:
    print("No Kubernetes events found for this Pod.")

else:
    for event in result["events"]:
        print("\nReason:", event["reason"])
        print("Type:", event["type"])
        print("Message:", event["message"])
        print("Count:", event["count"])

print("\n============================================")