#!/usr/bin/env python3
import argparse, json, os, sys
from urllib.request import Request, urlopen
API = os.environ.get("NIBVOK_COURT_API", "http://localhost:8084")

def r(method, path, body=None):
    data = json.dumps(body).encode() if body else None
    req = Request(f"{API}{path}", data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req) as resp: return json.loads(resp.read())
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr); sys.exit(1)

def cmd_file(a):
    res = r("POST", "/v1/court/file", {"agent": a.agent, "charge": a.charge, "evidence": a.evidence})
    print(f"Filed: {res['case_id']}")

def cmd_trial(a):
    res = r("POST", f"/v1/court/trial/{a.case_id}")
    print(f"Trial: {res['status']}")

def cmd_verdict(a):
    res = r("POST", f"/v1/court/verdict/{a.case_id}", {"verdict": a.verdict, "sentence": a.sentence})
    print(f"Verdict: {res['verdict']}")

def cmd_list(a):
    path = f"/v1/court/?status={a.status}" if a.status else "/v1/court/"
    res = r("GET", path)
    for c in res["cases"]: print(f"  [{c['status']}] {c['agent']}: {c['charge'][:50]}")

p = argparse.ArgumentParser()
sp = p.add_subparsers()
fp = sp.add_parser("file"); fp.add_argument("--agent", required=True); fp.add_argument("--charge", required=True); fp.add_argument("--evidence"); fp.set_defaults(func=cmd_file)
tp = sp.add_parser("trial"); tp.add_argument("case_id"); tp.set_defaults(func=cmd_trial)
vp = sp.add_parser("verdict"); vp.add_argument("case_id"); vp.add_argument("--verdict", choices=["guilty","dismissed","probation"], required=True); vp.add_argument("--sentence"); vp.set_defaults(func=cmd_verdict)
lp = sp.add_parser("list"); lp.add_argument("--status"); lp.set_defaults(func=cmd_list)
a = p.parse_args()
if hasattr(a, 'func'): a.func(a)
else: p.print_help()
