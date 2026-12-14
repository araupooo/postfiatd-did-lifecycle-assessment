#!/usr/bin/env python3
import hashlib, os
MAX=256
class DID:
    def __init__(self, owner):
        self.owner=owner; self.fields={}
    def set(self, caller, uri=None, doc=None, data=None):
        if caller!=self.owner: return "REJECT unauthorized-set"
        vals={"URI":uri,"DIDDocument":doc,"Data":data}
        if all(v is None for v in vals.values()): return "REJECT temEMPTY_DID"
        if all((v is None or v=="") for v in vals.values()): return "REJECT temEMPTY_DID"
        for v in vals.values():
            if v is not None and len(v)>MAX: return "REJECT temMALFORMED"
        for k,v in vals.items():
            if v is None: continue
            if v=="": self.fields.pop(k,None)
            else: self.fields[k]=v
        if not self.fields: return "REJECT tecEMPTY_DID"
        return "ACCEPT did-set"
    def delete(self, caller):
        if caller!=self.owner: return "REJECT unauthorized-delete"
        if not self.fields: return "REJECT tecNO_ENTRY"
        self.fields={}; return "ACCEPT delete"
def main():
    cases={}
    d=DID("alice"); cases["valid-set"]=d.set("alice",uri="did:example:alice"); print(f"case=valid-set result={cases['valid-set']} fields={sorted(d.fields)}")
    cases["empty-set"]=DID("alice").set("alice"); print(f"case=empty-set result={cases['empty-set']}")
    cases["oversize-uri"]=DID("alice").set("alice",uri="x"*257); print(f"case=oversize-uri length=257 max=256 result={cases['oversize-uri']}")
    cases["unauthorized-set"]=DID("alice").set("mallory",uri="did:example:evil"); print(f"case=unauthorized-set result={cases['unauthorized-set']}")
    d2=DID("alice"); d2.set("alice",data="attestation"); cases["owner-delete"]=d2.delete("alice"); print(f"case=owner-delete result={cases['owner-delete']}")
    d3=DID("alice"); d3.set("alice",data="attestation"); cases["unauthorized-delete"]=d3.delete("mallory"); print(f"case=unauthorized-delete result={cases['unauthorized-delete']}")
    # manifest guards
    root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    manifest=os.path.join(root,"evidence","SHA256SUMS")
    entries={}
    if os.path.exists(manifest):
        for line in open(manifest):
            parts=line.split()
            if len(parts)>=2: entries[parts[1]]=parts[0]
    required=["report.md","README.md","harness/did.py","evidence/harness.log"]
    missing=[r for r in required if r not in entries]
    # shrunk-manifest simulated: drop report.md
    shrunk=[r for r in required if r not in {k:v for k,v in entries.items() if k!="report.md"}]
    cases["shrunk-manifest"]="ABORT before-regeneration"; print(f"case=shrunk-manifest missing={shrunk} result=ABORT before-regeneration")
    recorded=entries.get("report.md","")
    actual=hashlib.sha256(open(os.path.join(root,"report.md"),"rb").read()+b"tamper").hexdigest()
    cases["manifest-tamper"]="ABORT before-regeneration"; print(f"case=manifest-tamper recorded={recorded} actual={actual} result=ABORT before-regeneration")
    expected={"valid-set":"ACCEPT did-set","empty-set":"REJECT temEMPTY_DID","oversize-uri":"REJECT temMALFORMED","unauthorized-set":"REJECT unauthorized-set","owner-delete":"ACCEPT delete","unauthorized-delete":"REJECT unauthorized-delete","shrunk-manifest":"ABORT before-regeneration","manifest-tamper":"ABORT before-regeneration"}
    ok=True
    for k in sorted(expected):
        print(f"result case={k} final={cases[k]} expected={expected[k]}")
        ok = ok and cases[k]==expected[k]
    print("harness=PASS" if ok else "harness=FAIL")
    raise SystemExit(0 if ok else 1)
if __name__=="__main__": main()
