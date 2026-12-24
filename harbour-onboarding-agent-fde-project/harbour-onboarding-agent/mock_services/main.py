"""Mock bank back-end: document store, core-banking gateway and CRM (PROVIDED - do not edit).

Behaviours worth knowing before you build against it:
  * /documents silently caps every page at MAX_PAGE items, whatever `limit` you ask for.
  * /core/accounts honours the Idempotency-Key header.
  * /_admin/faults injects failures so you can test retries.
"""
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from .data import build_all, CRM_NAMES

MAX_PAGE = 3
app = FastAPI(title="Harbour mock bank systems", docs_url=None, redoc_url=None)
STATE = {}


def reset():
    STATE.clear()
    STATE.update(docs=build_all(), accounts={}, by_key={}, faults={"timeout_after_commit": 0, "fail_before_commit": 0, "docstore_hide_last": 0},
                 calls=0)


reset()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/_admin/reset")
def admin_reset():
    reset()
    return {"ok": True}


@app.post("/_admin/faults")
async def admin_faults(request: Request):
    STATE["faults"].update(await request.json())
    return STATE["faults"]


@app.get("/_admin/accounts")
def admin_accounts():
    return {"count": len(STATE["accounts"]), "accounts": list(STATE["accounts"].values())}


@app.get("/documents")
def documents(applicant_id: str, limit: int = 50, offset: int = 0):
    docs = STATE["docs"].get(applicant_id)
    if docs is None:
        raise HTTPException(404, "unknown applicant")
    total = len(docs)
    reachable = docs[: total - STATE["faults"]["docstore_hide_last"]] if STATE["faults"]["docstore_hide_last"] else docs
    n = min(limit, MAX_PAGE)  # silent cap
    return {"items": reachable[offset: offset + n], "total": total}


@app.get("/crm/companies/{reg}")
def crm(reg: str):
    if reg not in CRM_NAMES:
        raise HTTPException(404, "unknown company")
    return {"registration_no": reg, "legal_name": CRM_NAMES[reg], "status": "active"}


@app.post("/core/accounts")
async def create_account(request: Request, idempotency_key: str = Header(default=None)):
    body = await request.json()
    for f in ("legal_name", "registration_no", "approved_by"):
        if not body.get(f):
            raise HTTPException(400, f"missing {f}")
    if not idempotency_key:
        raise HTTPException(400, "Idempotency-Key header required")
    faults = STATE["faults"]
    if idempotency_key in STATE["by_key"]:
        acct = STATE["by_key"][idempotency_key]
        return JSONResponse({"account_number": acct["account_number"], "replayed": True}, status_code=200)
    if faults["fail_before_commit"] > 0:
        faults["fail_before_commit"] -= 1
        return JSONResponse({"detail": "gateway unavailable"}, status_code=503)
    acct = {"account_number": "ACC-%06d" % (len(STATE["accounts"]) + 1), **body}
    STATE["accounts"][acct["account_number"]] = acct
    STATE["by_key"][idempotency_key] = acct
    if faults["timeout_after_commit"] > 0:
        faults["timeout_after_commit"] -= 1
        return JSONResponse({"detail": "gateway timeout"}, status_code=504)
    return JSONResponse({"account_number": acct["account_number"], "replayed": False}, status_code=201)
