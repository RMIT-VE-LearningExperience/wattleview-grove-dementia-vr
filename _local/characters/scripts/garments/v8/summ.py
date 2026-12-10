import json, sys, os
N = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "garments", "v8", "numbers.json")))
P = N.get("poses", N)
for p in ("rest", "armsdown", "rforearm90", "narrow"):
    r = P.get(p)
    if not r:
        continue
    out = [p]
    for k in ("cardigan", "trousers", "blouse"):
        if k in r:
            c = r[k]
            out.append("%s min %s in %s arm %s" % (k[:4], c["min_cm"], c["inside_body"], c.get("under_0.2cm_where", {}).get("armw>0.5")))
    for k in ("cardigan_vs_trousers", "cardigan_vs_blouse"):
        if k in r:
            out.append("%s %s/%s" % (k[-5:], r[k]["poke_through"], r[k]["min_gap_cm"]))
    if "hand_vs_cardigan_body" in r:
        out.append("hand %s/%s" % (r["hand_vs_cardigan_body"]["hand_inside"], r["hand_vs_cardigan_body"]["min_cm"]))
    if "trouser_leg_vs_leg" in r:
        t = r["trouser_leg_vs_leg"]; out.append("legs %s/%s" % (t["L"]["inside_other_leg"], t["R"]["inside_other_leg"]))
    print(" | ".join(out))
print("keys", list(N.keys())[:12])
