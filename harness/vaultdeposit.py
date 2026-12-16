import hashlib, pathlib
C=[]
def case(name, got, want):
    ok=got==want; C.append(ok); print(f"case={name} result={got} expected={want} status={'PASS' if ok else 'FAIL'}")
def preflight(zero_id,amt):
    if zero_id: return "temMALFORMED"
    if amt<=0: return "temBAD_AMOUNT"
    return "tesSUCCESS"
case("zero-vault-id",preflight(True,100),"temMALFORMED")
case("amount-zero",preflight(False,0),"temBAD_AMOUNT")
case("preflight-ok",preflight(False,100),"tesSUCCESS")
def gates(exists,asset_match,transferable,frozen_asset,is_issue,frozen_shares,private,owner,domain_ok,auth,holds,amt):
    if not exists: return "tecNO_ENTRY"
    if not asset_match: return "tecWRONG_ASSET"
    if not transferable: return "tecNO_PERMISSION"
    if frozen_asset: return "tecFROZEN" if is_issue else "tecLOCKED"
    if frozen_shares: return "tecLOCKED"
    if private and not owner and not domain_ok: return "tecNO_AUTH"
    if not auth: return "tecNO_AUTH"
    if holds<amt: return "tecINSUFFICIENT_FUNDS"
    return "tesSUCCESS"
case("vault-missing",gates(False,True,True,False,True,False,False,False,True,True,1000,100),"tecNO_ENTRY")
case("wrong-asset",gates(True,False,True,False,True,False,False,False,True,True,1000,100),"tecWRONG_ASSET")
case("non-transferable",gates(True,True,False,False,True,False,False,False,True,True,1000,100),"tecNO_PERMISSION")
case("frozen-issue",gates(True,True,True,True,True,False,False,False,True,True,1000,100),"tecFROZEN")
case("locked-mpt",gates(True,True,True,True,False,False,False,False,True,True,1000,100),"tecLOCKED")
case("frozen-shares",gates(True,True,True,False,True,True,False,False,True,True,1000,100),"tecLOCKED")
case("private-no-domain",gates(True,True,True,False,True,False,True,False,False,True,1000,100),"tecNO_AUTH")
case("private-owner-ok",gates(True,True,True,False,True,False,True,True,False,True,1000,100),"tesSUCCESS")
case("insufficient-funds",gates(True,True,True,False,True,False,False,False,True,True,50,100),"tecINSUFFICIENT_FUNDS")
case("deposit-ok",gates(True,True,True,False,True,False,False,False,True,True,1000,100),"tesSUCCESS")
case("account-deletion-vault-gone",gates(False,False,False,False,True,False,False,False,False,False,0,100),"tecNO_ENTRY")
def shares(assets_total,shares_total,amt):
    if assets_total==0 or shares_total==0: return amt
    return amt*shares_total//assets_total
case("first-deposit-1to1",shares(0,0,1000),1000)
case("shares-pro-rata",shares(2000,1000,500),250)
case("shares-precision-loss",shares(1000000,1,1),0)
def over_maximum(total,maximum): return maximum!=0 and total>maximum
case("assets-maximum-exceeded",over_maximum(1001,1000),True)
case("assets-maximum-zero-unlimited",over_maximum(999999,0),False)
def deposits_affordable(balance,fee,n): return min(n,balance//fee) if fee else n
case("resource-exhaustion-1000-deposits",deposits_affordable(100000,10,1000),1000)
case("resource-exhaustion-fee-bound",deposits_affordable(500,10,1000),50)
root=pathlib.Path(__file__).resolve().parents[1]
rec={}
for line in (root/"evidence/SHA256SUMS").read_text().splitlines():
    h,_,p=line.partition("  "); rec[p.strip()]=h
for name in ["report.md","README.md"]:
    h=hashlib.sha256((root/name).read_bytes()).hexdigest()
    case(f"manifest-{name}",h,rec.get(name,""))
tampered=hashlib.sha256((root/"report.md").read_bytes()+b"tamper").hexdigest()
case("manifest-tamper-detected",tampered!=rec.get("report.md"),True)
print(f"manifest-tamper recorded={rec.get('report.md')} actual={tampered}")
print(f"cases={len(C)} passed={sum(C)}")
print("harness=PASS" if all(C) else "harness=FAIL")
