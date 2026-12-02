
from datetime import datetime, timezone
from threading import Lock
from uuid import uuid4

from kubernetes import client

from app.services.kubernetes.client import initialize_kubernetes_clients


# Strict allowlist: OpsPilot cannot modify other workloads.
ALLOWED_NAMESPACE = "default"
ALLOWED_DEPLOYMENT = "opspilot-demo"
MIN_REPLICAS = 1
MAX_REPLICAS = 3

# Demo MVP storage. Replaced with PostgreSQL in a later version.
proposals = {}
audit_log = []
store_lock = Lock()


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def create_proposal(action: str, replicas: int | None = None):
    if action not in ("restart_deployment", "scale_deployment"):
        raise ValueError("Action is not allowlisted.")

    if action == "scale_deployment":
        if replicas is None or not MIN_REPLICAS <= replicas <= MAX_REPLICAS:
            raise ValueError(
                f"Replicas must be between {MIN_REPLICAS} and {MAX_REPLICAS}."
            )
    elif replicas is not None:
        raise ValueError("Replicas must not be provided for a restart.")

    proposal_id = str(uuid4())

    proposal = {
        "id": proposal_id,
        "action": action,
        "namespace": ALLOWED_NAMESPACE,
        "deployment": ALLOWED_DEPLOYMENT,
        "replicas": replicas,
        "status": "pending",
        "created_at": timestamp(),
        "decided_at": None,
        "executed_at": None,
        "result": None,
    }

    with store_lock:
        proposals[proposal_id] = proposal.copy()
        audit_log.append({
            "proposal_id": proposal_id,
            "event": "proposal_created",
            "timestamp": timestamp(),
        })

    return proposal


def get_proposal(proposal_id: str):
    with store_lock:
        proposal = proposals.get(proposal_id)
        return proposal.copy() if proposal else None


def list_proposals():
    with store_lock:
        return [item.copy() for item in proposals.values()]


def list_audit_events():
    with store_lock:
        return [item.copy() for item in audit_log]


def reject_proposal(proposal_id: str):
    with store_lock:
        proposal = proposals.get(proposal_id)

        if not proposal:
            raise ValueError("Proposal not found.")

        if proposal["status"] != "pending":
            raise ValueError("Only pending proposals can be rejected.")

        proposal["status"] = "rejected"
        proposal["decided_at"] = timestamp()

        audit_log.append({
            "proposal_id": proposal_id,
            "event": "proposal_rejected",
            "timestamp": timestamp(),
        })

        return proposal.copy()


def approve_and_execute(proposal_id: str):
    # Reserve the proposal before executing it. This prevents two
    # simultaneous approval requests from executing the same action.
    with store_lock:
        proposal = proposals.get(proposal_id)

        if not proposal:
            raise ValueError("Proposal not found.")

        if proposal["status"] != "pending":
            raise ValueError("Only pending proposals can be approved.")

        proposal["status"] = "executing"
        proposal["decided_at"] = timestamp()

        audit_log.append({
            "proposal_id": proposal_id,
            "event": "approval_granted",
            "timestamp": timestamp(),
        })

        action = proposal["action"]
        namespace = proposal["namespace"]
        deployment_name = proposal["deployment"]
        replicas = proposal["replicas"]

    try:
        if namespace != ALLOWED_NAMESPACE or deployment_name != ALLOWED_DEPLOYMENT:
            raise ValueError("Target is outside the remediation allowlist.")

        _, apps_v1 = initialize_kubernetes_clients()

        # Confirm the exact target exists before changing it.
        deployment = apps_v1.read_namespaced_deployment(
            name=ALLOWED_DEPLOYMENT,
            namespace=ALLOWED_NAMESPACE,
        )

        if action == "restart_deployment":
            annotations = (
                deployment.spec.template.metadata.annotations or {}
            )
            annotations["kubectl.kubernetes.io/restartedAt"] = timestamp()

            apps_v1.patch_namespaced_deployment(
                name=ALLOWED_DEPLOYMENT,
                namespace=ALLOWED_NAMESPACE,
                body={
                    "spec": {
                        "template": {
                            "metadata": {
                                "annotations": annotations
                            }
                        }
                    }
                },
            )

            result = "Rolling restart triggered successfully."

        elif action == "scale_deployment":
            if replicas is None or not MIN_REPLICAS <= replicas <= MAX_REPLICAS:
                raise ValueError("Replica count is outside the allowed range.")

            apps_v1.patch_namespaced_deployment_scale(
                name=ALLOWED_DEPLOYMENT,
                namespace=ALLOWED_NAMESPACE,
                body={"spec": {"replicas": replicas}},
            )

            result = f"Deployment scaled to {replicas} replicas."

        else:
            raise ValueError("Action is not allowlisted.")

        with store_lock:
            proposal = proposals[proposal_id]
            proposal["status"] = "executed"
            proposal["executed_at"] = timestamp()
            proposal["result"] = result

            audit_log.append({
                "proposal_id": proposal_id,
                "event": "execution_succeeded",
                "timestamp": timestamp(),
                "result": result,
            })

            return proposal.copy()

    except Exception as error:
        with store_lock:
            proposal = proposals[proposal_id]
            proposal["status"] = "failed"
            proposal["executed_at"] = timestamp()
            proposal["result"] = str(error)

            audit_log.append({
                "proposal_id": proposal_id,
                "event": "execution_failed",
                "timestamp": timestamp(),
                "result": str(error),
            })

        raise
