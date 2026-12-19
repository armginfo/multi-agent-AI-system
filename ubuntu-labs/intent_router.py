"""Local CSIP teaching lab. Put next to practice.py, then run python3 -B intent_router.py.
Use --self-test for offline checks. The model only chooses an intent.
Source records, team actions and missing evidence are simulated by practice.py.
"""
import argparse
import json
import time
from unittest.mock import patch
from http.client import HTTPException
import practice as p

TEAMS = {"cost":["member"], "status":["claims"], "both":["member","claims"], "other":[]}
SCHEMA = {"type":"object", "required":["intent"], "additionalProperties":False,
          "properties":{"intent":{"type":"string","enum":list(TEAMS)}}}
TASK = """Classify the question. Do not answer it.

cost = visit price or copay only
status = claim progress or payment status only
both = two explicit requests, one for each
other = neither or unclear

Examples:
Did the insurer pay my claim? => status
My copay and the outcome of my claim? => both
How much is my appointment? => cost

Return JSON with one key named intent.

Question: """
NEW = [
    ("What is my share of the clinic fee?", "cost"),
    ("Is my reimbursement still pending?", "status"),
    ("Has my claim settled, and how much will the next visit cost?", "both"),
    ("Can I change my address?", "other"),
    ("Find an eye doctor near me.", "other"),
    ("Please check the progress of claim CLM-782.", "status"),
]

def classify(model, question):
    res = p.request("/api/chat", {"model":model, "stream":False, "format":SCHEMA,
        "messages":[{"role":"user","content":TASK+question}],
        "options":{"temperature":0,"num_ctx":2048,"num_predict":40}})
    obj=json.loads(res["message"]["content"])
    if type(obj) is not dict or set(obj)!={"intent"} or type(obj["intent"]) is not str or obj["intent"] not in TEAMS:
        raise ValueError("Unexpected model fields or label")
    return obj["intent"]

def routed(model, case, partial=False):
    # Adapter for the original lab prompt. No lookup occurs before validation.
    decision={}
    class NeedsReview(Exception):
        pass
    def choose(tag,prompt):
        question=prompt.partition("no duplicates. ")[2]
        if not question:
            raise ValueError("Unexpected practice.py prompt")
        label=classify(tag,question)
        decision.update(intent=label,question=question)
        if label=="other":
            raise NeedsReview
        return {"teams":TEAMS[label].copy()}
    with patch.object(p,"infer",side_effect=choose):
        try:
            result=p.route(case,partial,model)
        except NeedsReview:
            return dict(**decision,selected=[],outcome="REVIEW",steps=[])
    result["intent"]=decision["intent"]
    return result

def check(model):
    rows=[]
    for name,partial in [("fee",False),("claim",False),("both",False),("both",True)]:
        before=time.monotonic()
        try:
            item=routed(model,name,partial)
            ok=item["outcome"]==("INCOMPLETE" if partial else "COMPLETE")
            if partial:
                ok=ok and any(s["team"]=="claims" and s["status"] is None and s["source"] is None for s in item["steps"])
        except (ValueError,KeyError,TypeError):
            item={"outcome":"INVALID","steps":[]}
            ok=False
        item.update(case=name+("-partial" if partial else ""),passed=ok,ms=round(1000*(time.monotonic()-before)))
        rows.append(item)
    for question,expected in NEW:
        before=time.monotonic()
        try:
            actual=classify(model,question)
        except (ValueError,KeyError,TypeError):
            actual="INVALID"
        rows.append(dict(case=question,expected=expected,intent=actual,passed=actual==expected,
                         ms=round(1000*(time.monotonic()-before))))
    return rows

def self_test():
    def mock(label):
        return {"message":{"content":json.dumps({"intent":label})}}
    labels=["cost","status","both","both"]+[expected for _,expected in NEW]
    with patch.object(p,"request",side_effect=[mock(x) for x in labels]):
        rows=check("mock")
        assert all(r["passed"] for r in rows)
        assert rows[2]["steps"][0]["estimate_usd"]==15 and rows[2]["steps"][1]["status"]=="Pending"
    for label in ("both","other"):
        with patch.object(p,"request",return_value=mock(label)):
            r=routed("mock","fee")
            assert r["steps"]==[] and r["outcome"]=="REVIEW"
    for bad in ('{"teams":["Team A","Team B"]}', '{"intent":"status","claims":"paid"}','{"intent":"wrong"}','broken'):
        with patch.object(p,"request",return_value={"message":{"content":bad}}):
            try:
                routed("mock","claim")
            except ValueError:
                continue
            raise AssertionError("Unvalidated output")
    print("Offline checks passed with mock replies. No model called.")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model",default="mistral:7b-instruct-q4_0")
    parser.add_argument("--self-test",action="store_true")
    args=parser.parse_args()
    if args.self_test:
        self_test()
        return
    if args.model not in p.models():
        raise SystemExit("No matching installed local Mistral. Check python3 -B practice.py models.")
    rows=check(args.model)
    path=p.run_folder("intent")/"results.json"
    p.save(path,dict(model=args.model,scope="Synthetic routing and simulated lookups",rows=rows))
    for r in rows:
        print("PASS" if r["passed"] else "REVIEW",r["case"],"->",r.get("intent","INVALID"),r.get("outcome",""),r["ms"],"ms")
    print("Original routes",sum(r["passed"] for r in rows[:3]),"/ 3")
    print("Missing evidence",rows[3]["outcome"])
    print("New questions",sum(r["passed"] for r in rows[4:]),"/ 6")
    print("Evidence",path)

if __name__=="__main__":
    try:
        main()
    except (OSError,HTTPException,ValueError,KeyError,TypeError) as e:
        raise SystemExit("Stopped. Check local Ollama and the lab files. "+str(e))
