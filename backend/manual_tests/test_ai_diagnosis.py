
from app.services.ai.diagnosis import diagnose_incident

sample_evidence = {
    "pod_name": "opspilot-demo-test",
    "namespace": "default",
    "pod_details": {
        "phase": "Running",
        "containers": [
            {
                "name": "opspilot-demo",
                "restart_count": 5,
                "ready": True,
                "state": "running"
            }
        ]
    },
    "logs": {
        "container": [
            "Database connection timeout",
            "Failed to connect to database",
            "Retrying database connection"
        ]
    },
    "events": {
        "events": [
            {
                "reason": "BackOff",
                "message": "Back-off restarting failed container"
            }
        ]
    },
    "metrics": {
        "cpu_usage_cores": 0.15,
        "memory_usage_bytes": 268435456,
        "restart_count": 5
    }
}

if __name__ == "__main__":
    print("Testing OpsPilot AI diagnosis...\n")

    diagnosis = diagnose_incident(sample_evidence)

    print("\n========== AI DIAGNOSIS ==========")
    print(diagnosis.model_dump_json(indent=2))
    print("=================================")
