from fastapi import FastAPI
import requests
import os

app = FastAPI()

# Detect Docker
def running_in_docker():
    return os.path.exists("/.dockerenv")

# Fix host when inside Docker
def fix_host(url: str) -> str:
    if running_in_docker():
        if "localhost" in url:
            url = url.replace("localhost", "host.docker.internal")
    return url

# ----------------------------
# Config (from env or default)
# ----------------------------
SERVICENOW_INSTANCE = fix_host(os.getenv("SERVICENOW_INSTANCE", "https://dev272254.service-now.com/"))
SERVICENOW_USER = os.getenv("SERVICENOW_USER", "admin")
SERVICENOW_PASS = os.getenv("SERVICENOW_PASS", "JUjl2bO7u+*M")
HEADERS = {"Content-Type": "application/json", "Accept": "application/json"}

RUNDECK_URL = fix_host(os.getenv("RUNDECK_URL", "http://localhost:4440"))
RUNDECK_API_TOKEN = os.getenv("RUNDECK_API_TOKEN", "your-rundeck-token")
RUNDECK_JOB_ID = os.getenv("RUNDECK_JOB_ID", "job-uuid")

# ----------------------------
# ServiceNow Endpoints
# ----------------------------
@app.post("/create_incident")
def create_incident(data: dict):
    software = data.get("software", "Unknown")
    url = f"{SERVICENOW_INSTANCE}/api/now/table/incident"
    payload = {
        "short_description": f"Software installation request for {software}",
        "urgency": "2",
        "impact": "2"
    }

    print(f"[MCP] Sending to ServiceNow: {payload}")
    response = requests.post(url, auth=(SERVICENOW_USER, SERVICENOW_PASS),
                             headers=HEADERS, json=payload, timeout=30)
    print(f"[MCP] Response {response.status_code}: {response.text}")

    if not response.ok:
        return {"error": True, "status": response.status_code, "body": response.text}

    result = response.json().get("result", {})
    return {"ticket_number": result.get("number"), "sys_id": result.get("sys_id")}


@app.post("/update_incident")
def update_incident(data: dict):
    sys_id = data.get("sys_id")
    status = data.get("status", "In Progress")
    url = f"{SERVICENOW_INSTANCE}/api/now/table/incident/{sys_id}"
    payload = {
        "state": "2" if status.lower() == "approved" else "8" if status.lower() == "rejected" else "1",
        "comments": f"Status updated via MCP: {status}"
    }

    response = requests.patch(url, auth=(SERVICENOW_USER, SERVICENOW_PASS),
                              headers=HEADERS, json=payload, timeout=30)
    print(f"[MCP] Incident update response {response.status_code}: {response.text}")
    response.raise_for_status()
    return {"status": "success", "new_state": status}

# ----------------------------
# Rundeck Endpoint
# ----------------------------
@app.post("/run_rundeck_job")
def run_rundeck_job(data: dict):
    software = data.get("software", "Unknown")
    headers = {
        "X-Rundeck-Auth-Token": RUNDECK_API_TOKEN,
        "Content-Type": "application/json"
    }
    url = f"{RUNDECK_URL}/api/41/job/{RUNDECK_JOB_ID}/run"
    payload = {"options": {"software": software}}
    resp = requests.post(url, headers=headers, json=payload, timeout=30)
    print(f"[MCP] Rundeck response {resp.status_code}: {resp.text}")
    resp.raise_for_status()
    return resp.json()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)
