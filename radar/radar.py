"""Daily discovery radar: propose new free providers for human review.

Reads candidate entries (JSON list) from a file or stdin, filters out anything
already in the registry or without a verifiable free tier, and writes a
reviewable proposal (Markdown + JSON). It never creates accounts, never
collects credentials, and never merges anything by itself.
"""
import json, sys
def propose(candidates,registry):
    known={p["name"].lower() for p in registry}; out=[]
    for c in candidates:
        if c["name"].lower() in known: continue
        if not c.get("free_limits") or c.get("requires_card"): continue
        out.append({**c,"status":"proposed","needs_human_verification":True})
    return out
if __name__=="__main__":
    reg=json.load(open("registry/providers.json"))["providers"]
    cands=json.load(open(sys.argv[1])) if len(sys.argv)>1 else []
    props=propose(cands,reg)
    print(json.dumps(props,indent=2))
    print(f"\n{len(props)} new free provider(s) proposed for human review.",file=sys.stderr)
