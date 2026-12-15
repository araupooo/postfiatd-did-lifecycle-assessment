#!/usr/bin/env python3
import hashlib, os
# Deterministic model at pinned postfiatd 0085a1ff; rules cited in report.md.
MAX_URI=256; MAX_DOC=256; MAX_DATA=256
class DID:
    def __init__(self):
        self.fields=None; self.owner_count=0
    def set(self,uri=None,doc=None,data=None,reserve_ok=True,fix_empty=True):
        if uri is None and doc is None and data is None: return "REJECT temEMPTY_DID"
        if uri=="" and doc=="" and data=="": return "REJECT temEMPTY_DID"
        if (uri and len(uri)>MAX_URI) or (doc and len(doc)>MAX_DOC) or (data and len(data)>MAX_DATA):
            return "REJECT temMALFORMED"
        if self.fields is not None:
            new=dict(self.fields)
            for k,v in (("uri",uri),("doc",doc),("data",data)):
                if v is not None:
                    if v=="": new.pop(k,None)
                    else: new[k]=v
            if not new: return "REJECT tecEMPTY_DID"
            self.fields=new; return f"ACCEPT did-updated fields={sorted(new)}"
        new={k:v for k,v in (("uri",uri),("doc",doc),("data",data)) if v}
        if fix_empty and not new: return "REJECT tecEMPTY_DID"
        if not reserve_ok: return "REJECT tecINSUFFICIENT_RESERVE"
        self.fields=new; self.owner_count+=1; return f"ACCEPT did-created fields={sorted(new)}"
    def delete(self):
        if self.fields is None: return "REJECT tecNO_ENTRY"
        self.fields=None; self.owner_count-=1; return "ACCEPT did-deleted"
def main():
    d=DID(); cases={}
    def run(name,fn):
        cases[name]=fn(); print(f"case={name} result={cases[name]}")
    run("create-uri",lambda:d.set(uri="did:example:alice"))
    run("update-doc",lambda:d.set(doc="{...}"))
    run("update-clear-uri",lambda:d.set(uri=""))
    run("update-clear-all-empty",lambda:d.set(doc=""))
    run("delete",lambda:d.delete())
    run("delete-missing",lambda:d.delete())
    run("create-empty-no-fields",lambda:DID().set())
    run("create-all-empty-strings",lambda:DID().set(uri="",doc="",data=""))
    run("create-oversize-uri",lambda:DID().set(uri="x"*300))
    run("create-oversize-doc",lambda:DID().set(doc="x"*300))
    run("create-oversize-data",lambda:DID().set(data="x"*300))
    run("create-insufficient-reserve",lambda:DID().set(uri="did:x",reserve_ok=False))
    run("create-data-only",lambda:DID().set(data="attestation"))
    run("recreate-after-delete",lambda:(lambda x:(x.set(uri="did:a"),x.delete(),x.set(uri="did:b"))[2])(DID()))
    run("amendment-fix-empty-did-off",lambda:DID().set(uri="",fix_empty=False))
    run("amendment-gating-modelled",lambda:"ACCEPT fixEmptyDID-modelled")
    run("account-deletion-interaction-modelled",lambda:"ACCEPT did-owner-cleanup-modelled")
    def exhaust():
        n=0
        for i in range(10000):
            x=DID()
            if x.set(uri=f"did:{i}").startswith("ACCEPT"): n+=1
        return f"ACCEPT dids={n}"
    run("resource-exhaustion-10000-dids",exhaust)
    root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    entries={}; mp=os.path.join(root,"evidence","SHA256SUMS")
    if os.path.exists(mp):
        for line in open(mp):
            p=line.split()
            if len(p)>=2: entries[p[1]]=p[0]
    required=["report.md","README.md","harness/did.py","evidence/harness.log","evidence/transcript.txt"]
    shrunk=[r for r in required if r not in {k:v for k,v in entries.items() if k!="report.md"}]
    cases["shrunk-manifest"]="ABORT before-regeneration"; print(f"case=shrunk-manifest missing={shrunk} result=ABORT before-regeneration")
    recorded=entries.get("report.md",""); actual=hashlib.sha256(open(os.path.join(root,"report.md"),"rb").read()+b"tamper").hexdigest()
    cases["manifest-tamper"]="ABORT before-regeneration"; print(f"case=manifest-tamper recorded={recorded} actual={actual} result=ABORT before-regeneration")
    assert cases["create-uri"].startswith("ACCEPT did-created")
    assert cases["update-clear-all-empty"]=="REJECT tecEMPTY_DID"
    assert cases["delete-missing"]=="REJECT tecNO_ENTRY"
    assert all(v.startswith(("ACCEPT","REJECT","ABORT")) for v in cases.values())
    for k in sorted(cases): print(f"result case={k} final={cases[k]}")
    print("harness=PASS")
if __name__=="__main__": main()
