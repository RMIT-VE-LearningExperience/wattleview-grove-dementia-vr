"""Round 1 face targets (system Python). 2026-11-23."""
import json, numpy as np, os
C = os.path.join(os.path.dirname(__file__), "..", "cache")
def L(n): return np.array(json.load(open(os.path.join(C, "verts_%s.json" % n))), dtype=np.float64)
def M(w):
    t = sum(w.values()); return sum(L(n) * (v / t) for n, v in w.items())
AGE = M({"Walter":1,"Lorenzo":1,"Grace":1,"Sook-ja":1}) - M({"Bruce":1,"Orlando":1,"Aera":1,"Tuya":1})
T = {
 "Maria40_T1": ({"Jelena":.40,"Celeste":.35,"Vivian":.25}, 0.10),
 "Maria40_T2": ({"Jelena":.55,"Celeste":.30,"Vivian":.15}, 0.20),
 "Maria40_T3": ({"Celeste":.55,"Vivian":.25,"Jelena":.20}, 0.20),
 "David_T1": ({"Orlando":.70,"Bruce":.30}, 0.15),
 "David_T2": ({"Orlando":.55,"Victor":.25,"Bruce":.20}, 0.15),
 "David_T3": ({"Victor":.50,"Orlando":.30,"Bruce":.20}, 0.10),
 "Enzo_T1": ({"Orlando":.35,"Lorenzo":.30,"Dominic":.20,"Jorge":.15}, 0.30),
 "Enzo_T2": ({"Lorenzo":.40,"Orlando":.35,"Victor":.25}, 0.30),
 "Enzo_T3": ({"Lorenzo":.35,"Orlando":.30,"Jorge":.20,"Bruce":.15}, 0.35),
}
if __name__ == "__main__":
    for name, (w, k) in T.items():
        f = M(w) - k * AGE
        json.dump([round(float(x), 5) for x in f], open(os.path.join(C, "verts_%s_target.json" % name), "w"))
        print(name, "ok", len(f) // 3)
