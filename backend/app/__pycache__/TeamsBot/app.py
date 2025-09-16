# app.py
import os
import json
import sqlite3
import requests
from datetime import datetime

from aiohttp import web
from botbuilder.core import BotFrameworkAdapter, TurnContext, BotFrameworkAdapterSettings
from botbuilder.schema import Activity, ActivityTypes, Attachment

# ==========

# Config
# ==========
MCP_SERVER = os.getenv("MCP_SERVER", "http://localhost:5000")

# Use absolute DB path so you always open the same file, regardless of working dir
DB_FILE = os.path.join(os.path.dirname(__file__), "bot_data.db")

# ==========
# DB
# ==========
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            software TEXT NOT NULL,
            status TEXT NOT NULL,
            sn_ticket TEXT,
            sn_sysid TEXT,
            rundeck_job TEXT,
            rundeck_status TEXT,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    return conn

CONN = init_db()
CUR = CONN.cursor()

# ==========
# MCP client helpers
# ==========
def mcp_create_incident(software: str):
    try:
        resp = requests.post(f"{MCP_SERVER}/create_incident", json={"software": software}, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        return data.get("ticket_number"), data.get("sys_id"), None
    except Exception as e:
        return None, None, str(e)

def mcp_update_incident(sys_id: str, status: str):
    try:
        resp = requests.post(f"{MCP_SERVER}/update_incident", json={"sys_id": sys_id, "status": status}, timeout=30)
        ok = resp.ok
        body = None if ok else resp.text
        return ok, body
    except Exception as e:
        return False, str(e)

def mcp_run_rundeck(software: str):
    try:
        resp = requests.post(f"{MCP_SERVER}/run_rundeck_job", json={"software": software}, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        # Rundeck returns various shapes; try common fields:
        job_id = data.get("id") or data.get("job", {}).get("id") or data.get("execution", {}).get("id")
        status = data.get("status") or data.get("execution", {}).get("status") or "running"
        return job_id, status, None
    except Exception as e:
        return None, None, str(e)

# ==========
# Adaptive Card builder
# ==========
def build_supervisor_card(request_id: int, software: str, sn_ticket: str, sn_sysid: str) -> dict:
    return {
        "type": "AdaptiveCard",
        "version": "1.4",
        "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
        "body": [
            {"type": "TextBlock", "text": "Supervisor Approval", "weight": "Bolder", "size": "Large"},
            {"type": "TextBlock", "text": f"Request ID: {request_id}", "wrap": True, "spacing": "Small"},
            {"type": "FactSet", "facts": [
                {"title": "Software:", "value": software},
                {"title": "SN Ticket:", "value": sn_ticket or "N/A"},
                {"title": "SN Sys ID:", "value": sn_sysid or "N/A"},
                {"title": "Requested at:", "value": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
            ]},
            {"type": "TextBlock", "text": "Approve or reject this request.", "wrap": True, "spacing": "Medium"}
        ],
        "actions": [
            {
                "type": "Action.Submit",
                "title": "✅ Approve",
                "data": {"type": "approval", "decision": "approve", "request_id": request_id}
            },
            {
                "type": "Action.Submit",
                "title": "❌ Reject",
                "data": {"type": "approval", "decision": "reject", "request_id": request_id}
            }
        ]
    }

def make_adaptive_card_attachment(card_json: dict) -> Attachment:
    return Attachment(
        content_type="application/vnd.microsoft.card.adaptive",
        content=card_json
    )

# ==========
# Bot
# ==========
SETTINGS = BotFrameworkAdapterSettings("", "")  # Emulator: leave app_id/app_password empty
ADAPTER = BotFrameworkAdapter(SETTINGS)
APP = web.Application()

async def on_message_activity(context: TurnContext):
    # Adaptive Card Action.Submit arrives with value dict in activity.value
    if getattr(context.activity, "value", None):
        data = context.activity.value
        if isinstance(data, dict) and data.get("type") == "approval":
            await handle_supervisor_decision(context, data)
            return

    # Otherwise handle plain text commands
    text = (context.activity.text or "").strip()
    if not text:
        await context.send_activity("Say `request <software>` to create a ticket, or use the approval buttons.")
        return

    lower = text.lower()
    if lower.startswith("request"):
        # Parse "request <software name>"
        software = text[len("request"):].strip()
        if not software:
            await context.send_activity("Please specify the software. Example: `request Teams V1.0`")
            return

        sn_ticket, sn_sysid, err = mcp_create_incident(software)
        status = "Created" if sn_ticket else "SN_FAIL"
        CUR.execute(
            "INSERT INTO requests (software, status, sn_ticket, sn_sysid, rundeck_job, rundeck_status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (software, status, sn_ticket or "SN_FAIL", sn_sysid or "", "", "", datetime.now().isoformat())
        )
        CONN.commit()
        request_id = CUR.lastrowid

        if sn_ticket:
            await context.send_activity(f"✅ Request logged for **{software}**. ServiceNow ticket **{sn_ticket}** created.")
        else:
            await context.send_activity(f"⚠️ Failed to create ServiceNow incident. Logged locally for **{software}** with Request ID **{request_id}**\n\nError: `{err}`")

        # Send Supervisor Approval card (in Emulator this shows to you; in Teams you'd send to a supervisor chat)
        card = build_supervisor_card(request_id, software, sn_ticket or "SN_FAIL", sn_sysid or "")
        await context.send_activity(Activity(
            type=ActivityTypes.message,
            attachments=[make_adaptive_card_attachment(card)]
        ))
        return

    elif lower.startswith("approve"):  # optional text fallback: approve <request_id>
        parts = text.split()
        if len(parts) == 2 and parts[1].isdigit():
            await handle_supervisor_decision(context, {"type": "approval", "decision": "approve", "request_id": int(parts[1])})
        else:
            await context.send_activity("Usage: `approve <request_id>`")
        return

    elif lower.startswith("reject"):  # optional text fallback: reject <request_id>
        parts = text.split()
        if len(parts) == 2 and parts[1].isdigit():
            await handle_supervisor_decision(context, {"type": "approval", "decision": "reject", "request_id": int(parts[1])})
        else:
            await context.send_activity("Usage: `reject <request_id>`")
        return

    else:
        await context.send_activity("Try:\n• `request Teams V1.0`\n• Use the Approve/Reject buttons on the card\n• Or `approve <request_id>` / `reject <request_id>`")

async def handle_supervisor_decision(context: TurnContext, data: dict):
    decision = (data.get("decision") or "").lower()
    request_id = data.get("request_id")

    if decision not in ("approve", "reject") or not isinstance(request_id, int):
        await context.send_activity("Invalid approval payload.")
        return

    # Load request
    CUR.execute("SELECT id, software, status, sn_ticket, sn_sysid FROM requests WHERE id=?", (request_id,))
    row = CUR.fetchone()
    if not row:
        await context.send_activity(f"Request ID **{request_id}** not found.")
        return

    _, software, cur_status, sn_ticket, sn_sysid = row

    if decision == "reject":
        # Update SN as rejected (comment/state update), then DB
        if sn_sysid:
            ok, err = mcp_update_incident(sn_sysid, "Rejected")
            if not ok:
                await context.send_activity(f"⚠️ SN update failed on reject: `{err}`")
        CUR.execute("UPDATE requests SET status=? WHERE id=?", ("Rejected", request_id))
        CONN.commit()
        await context.send_activity(f"❌ Request **{request_id}** for **{software}** rejected. SN Ticket: **{sn_ticket or 'N/A'}**")
        return

    # Approve path
    # 1) Update ServiceNow
    if sn_sysid:
        ok, err = mcp_update_incident(sn_sysid, "Approved")
        if not ok:
            await context.send_activity(f"⚠️ ServiceNow update failed on approve: `{err}` (continuing to trigger Rundeck)")
    # 2) Trigger Rundeck job via MCP
    job_id, rd_status, rd_err = mcp_run_rundeck(software)
    if not job_id:
        # Rundeck trigger failed; update DB anyway
        CUR.execute("UPDATE requests SET status=?, rundeck_job=?, rundeck_status=? WHERE id=?",
                    ("Approved", "", f"trigger_failed: {rd_err}", request_id))
        CONN.commit()
        await context.send_activity(f"✅ Approved **{software}** (Req **{request_id}**). ⚠️ Rundeck trigger failed: `{rd_err}`.")
        return

    # 3) Save to DB
    CUR.execute("UPDATE requests SET status=?, rundeck_job=?, rundeck_status=? WHERE id=?",
                ("Approved", str(job_id), rd_status or "running", request_id))
    CONN.commit()

    # 4) Notify
    await context.send_activity(
        f"✅ Approved **{software}** (Req **{request_id}**). "
        f"ServiceNow: **{sn_ticket or 'N/A'}**. "
        f"Rundeck job **{job_id}** started with status **{rd_status or 'running'}**."
    )

# ==========
# AIOHTTP wiring
# ==========
async def messages(req: web.Request) -> web.Response:
    body = await req.json()
    activity = Activity().deserialize(body)
    auth_header = req.headers.get("Authorization", "")

    async def aux_func(turn_context: TurnContext):
        if activity.type == ActivityTypes.message:
            await on_message_activity(turn_context)
        # Adaptive Card Action.Submit also lands as "message" with activity.value

    await ADAPTER.process_activity(activity, auth_header, aux_func)
    return web.Response(status=200)

APP.router.add_post("/api/messages", messages)

if __name__ == "__main__":
    print("Bot running at: http://localhost:3978/api/messages")
web.run_app(APP, host="0.0.0.0", port=3978)

