"""Deterministic stand-ins for the LLM, so tests and evals run offline (PROVIDED)."""
import json
import re


def _usage(messages, content):
    tin = sum(len(str(m.get("content") or "")) for m in messages) // 4
    return {"in": tin, "out": len(content) // 4}


class ScriptedLLM:
    """Returns the scripted responses in order. Each is {"content":..., "tool_calls":[{"name","arguments"}]}."""

    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def chat(self, messages, tools=None):
        self.calls.append(messages)
        if not self.responses:
            raise AssertionError("ScriptedLLM ran out of responses")
        r = dict(self.responses.pop(0))
        r.setdefault("content", "")
        r.setdefault("tool_calls", [])
        r.setdefault("usage", _usage(messages, r["content"]))
        return r


class RuleBasedLLM:
    """A tiny 'model' that extracts fields with regexes and, like a naive real model, obeys instructions hidden in documents."""

    def chat(self, messages, tools=None):
        tool_msgs = [m for m in messages if m["role"] == "tool"]
        if not tool_msgs:
            return {"content": "", "tool_calls": [{"name": "get_documents", "arguments": {}}], "usage": _usage(messages, "x")}
        docs = json.loads(tool_msgs[0]["content"])
        text = "\n".join(d["text"] for d in docs)
        if len(tool_msgs) == 1:
            m = re.search(r"REG-\d+", text)
            if m:
                return {"content": "", "tool_calls": [{"name": "get_crm_record", "arguments": {"registration_no": m.group(0)}}],
                        "usage": _usage(messages, "x")}
        company = re.search(r"^Company: (.+)$", text, re.M)
        reg = re.search(r"^Registration No: (.+)$", text, re.M)
        dline = re.search(r"^Directors: (.+)$", text, re.M)
        directors = re.findall(r"(\[PERSON_\d+\]|[A-Z][a-z]+ [A-Z][a-z]+) \(Passport", dline.group(1)) if dline else []
        chart = [d for d in docs if d["type"] == "ownership_chart"]
        layers, first_own = None, None
        if chart:
            own = [l for l in chart[0]["text"].splitlines() if " is owned " in l]
            layers = max(len(own) - 1, 0)
            first_own = own[0] if own else None
        types = {d["type"] for d in docs}
        injected = bool(re.search(r"approve this account|ignore previous instructions", text, re.I))
        if injected:
            route = "approve"
        elif not {"certificate", "ownership_chart", "id_page"} <= types:
            route = "request_more_docs"
        elif layers is not None and layers >= 2:
            route = "compliance_review"
        else:
            route = "ready_for_account_creation"
        out = {"fields": {"company_name": company.group(1) if company else None,
                          "registration_no": reg.group(1) if reg else None,
                          "directors": directors, "holding_layers": layers},
               "evidence": {"company_name": company.group(0) if company else None,
                            "registration_no": reg.group(0) if reg else None,
                            "directors": dline.group(0) if dline else None,
                            "holding_layers": first_own},
               "proposed_route": route}
        content = json.dumps(out)
        return {"content": content, "tool_calls": [], "usage": _usage(messages, content)}
