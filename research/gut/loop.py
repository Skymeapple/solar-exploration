"""One iteration of the loop: seal claims, run both arbiters in separate processes, log verdicts, graduate.

    python3 loop.py run      write ledger/ledger.jsonl (refuses to overwrite)
    python3 loop.py run2     append iteration 2 (PREREG-2.md) to the same chain
    python3 loop.py run3     append iteration 3 (PREREG-3.md)
    python3 loop.py run4     append iteration 4 (PREREG-4.md; proposals from generate_u.py)
    python3 loop.py lean     append the Lean verdict on lean/Gut.lean
    python3 loop.py replay   verify the hash chain, rerun every arbiter, rebuild `known`, compare
    python3 loop.py crosscheck  compare the arbiters' dimensions and cubic indices irrep by irrep
"""
import hashlib, json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(HERE, "ledger", "ledger.jsonl")
KNOWN = os.path.join(HERE, "ledger", "known.json")
TIMEOUT = 120


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()


def fsha(name):
    return sha(open(os.path.join(HERE, name), "rb").read())


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"))


class Ledger:
    def __init__(self, append=False):
        self.prev = json.loads(open(LEDGER).readlines()[-1])["hash"] if append else "0" * 64
        self.f = open(LEDGER, "a" if append else "x")

    def add(self, **r):
        r["prev_hash"] = self.prev
        r["ts"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        self.prev = r["hash"] = sha(canon(r))
        self.f.write(canon(r) + "\n")
        self.f.flush()


def arbitrate(name, claim):
    """Returns (verdict, diagnostic, seconds). The arbiter sees the claim only; a timeout or crash is `unknown`."""
    t = time.time()
    try:
        p = subprocess.run([sys.executable, os.path.join(HERE, name)], input=canon(claim), text=True,
                           capture_output=True, timeout=TIMEOUT)
        d = json.loads(p.stdout)
        return d["verdict"], d["diagnostic"], round(time.time() - t, 2)
    except (subprocess.TimeoutExpired, json.JSONDecodeError) as e:
        return "unknown", type(e).__name__, round(time.time() - t, 2)


def lab(n, *ks):
    return [int(i + 1 in ks) for i in range(n - 1)]


def family(n):                      # [2] + (N-4)[1bar]
    return [[lab(n, 2), 1], [lab(n, n - 1), n - 4]]


def mixed(n):                       # {2} + [2bar] + 8[1bar]
    s = lab(n, 1); s[0] = 2
    return [[s, 1], [lab(n, n - 2), 1], [lab(n, n - 1), 8]]


def claims():
    """(role, claim). Refutation targets and canaries go through the same path as real claims."""
    fam, mix = (lambda n: 3 * n * (n - 3) // 2), (lambda n: n * (n + 8))
    for n in range(5, 41):
        yield "refute:naive", dict(kind="G1", N=n, min=fam(n), witness=family(n))
    yield "claim", dict(kind="G1", N=3, min=27, witness=[[[0, 2], 1], [[1, 0], 7]])
    yield "claim", dict(kind="G1", N=4, min=34, witness=[[[1, 1, 0], 1], [[0, 0, 2], 1], [[1, 0, 0], 1]])
    for n in range(26, 41):
        yield "claim", dict(kind="G1", N=n, min=mix(n), witness=mixed(n))
    g2 = {7: (133, [-8, 2, 1]), 8: (156, [-9, 1, 1]), 9: (165, [-9, 0, 1, 0]), 10: (245, [-8, -1, 1, 0]),
          11: (341, [-6, -2, 1, 0, 0]), 12: (454, [-3, -3, 1, 0, 0]), 13: (611, [1, -4, 1, 0, 0, 0]),
          14: (903, [6, -5, 1, 0, 0, 0]), 15: (1265, [12, -6, 1, 0, 0, 0, 0]), 16: (1704, [19, -7, 1, 0, 0, 0, 0])}
    for n, (m, v) in g2.items():
        yield "claim", dict(kind="G2", N=n, min=m, content=v)
    yield "claim", dict(kind="G2all", N=7, min=133, content=[-8, 2, 1])
    yield "claim", dict(kind="G3", min=15, group="SU(5)")
    # canaries: every one is false
    yield "canary:anomalous", dict(kind="G1", N=5, min=15, witness=[[lab(5, 2), 1], [lab(5, 1), 1]])
    yield "canary:vectorlike", dict(kind="G1", N=5, min=10, witness=[[lab(5, 1), 1], [lab(5, 4), 1]])
    yield "canary:wrong-dim", dict(kind="G1", N=6, min=26, witness=family(6))
    yield "canary:not-minimal", dict(kind="G1", N=5, min=45, witness=[[lab(5, 2), 3], [lab(5, 4), 3]])
    yield "canary:sm-tie", dict(kind="G1", N=24, min=mix(24), witness=mixed(24))
    yield "canary:g2-replicated", dict(kind="G2", N=6, min=81, content=[-6, 3])
    yield "canary:g2-not-minimal", dict(kind="G2all", N=8, min=156, content=[-9, 1, 1])
    yield "canary:g3-wrong-group", dict(kind="G3", min=16, group="SO(10)")


ARB = [("A", "arbiter_a.py"), ("B", "arbiter_b.py")]
ARB2 = [("A", "arbiter_a2.py"), ("B", "arbiter_b2.py")]


def claims2():
    yield "claim", dict(kind="G2s", N=6, min=101, content=[-6, 3, 1])
    yield "canary:replicated", dict(kind="G2s", N=6, min=81, content=[-6, 3, 0])
    yield "canary:iteration-1-minimum", dict(kind="G2s", N=7, min=133, content=[-8, 2, 1])


ARB3 = [("A", "arbiter_a3.py"), ("B", "arbiter_b3.py")]
ARB4 = [("A", "arbiter_a4.py"), ("B", "arbiter_b4.py")]
KINDS = {"G2s": (ARB2, "PREREG-2.md"), "P1": (ARB3, "PREREG-3.md"), "P2": (ARB3, "PREREG-3.md"),
         "U1": (ARB4, "PREREG-4.md"), "U2": (ARB4, "PREREG-4.md")}


def naive(M, N):
    """(M,N) with the antifundamentals that cancel it: 3MN, or 4N plus a doublet if needed when M = 2."""
    f, b, o = (lambda n: lab(n, 1)), (lambda n: lab(n, n - 1)), (lambda n: [0] * (n - 1))
    w = [[f(M), f(N), 1], [o(M), b(N), M]] + ([[b(M), o(N), N]] if M > 2 else [[f(2), o(N), 1]] if N % 2 else [])
    return (3 * M * N if M > 2 else 4 * N + 2 * (N % 2)), w


def claims3():
    from generate_p import propose
    SM = [[[1], [1, 0], 1], [[0], [0, 1], 2], [[1], [0, 0], 1]]
    for M in range(2, 11):
        for N in range(max(M, 3), 11):
            d, w = propose(M, N)
            yield "claim", dict(kind="P1", M=M, N=N, min=d, witness=w)
            if M > 2 and naive(M, N)[0] != d:
                yield "refute:naive-3MN", dict(kind="P1", M=M, N=N, min=naive(M, N)[0], witness=naive(M, N)[1])
    yield "claim", dict(kind="P2", group=[2, 3], min=14, witness=SM)
    yield "canary:witten", dict(kind="P2", group=[2, 3], min=12, witness=SM[:2])
    yield "canary:p2-too-big", dict(kind="P2", group=[3, 3], min=27, witness=naive(3, 3)[1])
    yield "canary:tied-by-a-pair", dict(kind="P1", M=2, N=5, min=35, witness=[[[0], [0, 1, 0, 0], 1],
          [[0], [0, 0, 0, 1], 1], [[1], [1, 0, 0, 0], 1], [[1], [0, 0, 0, 1], 1]])
    yield "canary:cubic", dict(kind="P1", M=3, N=4, min=33, witness=[[[1, 0], [1, 0, 0], 1], [[0, 1], [0, 0, 0], 7]])
    yield "canary:wrong-dim", dict(kind="P1", M=3, N=3, min=26, witness=naive(3, 3)[1])


def known_from(records):
    v, st = {}, {}
    for r in records:
        if r["type"] == "proposed":
            st[r["claim_id"]] = r
        elif r["type"] == "verdict":
            v.setdefault(r["claim_id"], {})[r["arbiter"]["name"]] = r["verdict"]
    return [dict(claim_id=c, statement=st[c]["statement"]) for c in st
            if not st[c]["role"].startswith("canary") and v.get(c) in ({"A": "pass", "B": "pass"}, {"Lean": "pass"})]


def run(claims=claims, arbiters=ARB, prereg_file="PREREG.md", append=False):
    led, prereg, cs = Ledger(append), fsha(prereg_file), []
    for role, c in claims():        # seal everything before any verdict exists
        cid = sha(canon(c))[:16]
        led.add(type="proposed", claim_id=cid, problem_id=c["kind"], role=role, statement=c, prereg_id=prereg, tier=3)
        cs.append((cid, role, c))
    for cid, role, c in cs:
        for name, path in arbiters:
            v, why, dt = arbitrate(path, c)
            led.add(type="verdict", claim_id=cid, tier=1, verdict=v, diagnostic=why[:600],
                    arbiter=dict(name=name, version=fsha(path)[:16], config_hash=sha(f"timeout={TIMEOUT}")[:16],
                                 wall_time=dt))
            if role.startswith("canary") and v == "pass":
                led.add(type="halt", reason=f"canary {role} passed arbiter {name}")
                sys.exit(f"HALT: canary {role} passed arbiter {name}")
    k = known_from(map(json.loads, open(LEDGER)))
    json.dump(k, open(KNOWN, "w"), indent=1)
    summary()


def run2():
    if any('"G2s"' in l for l in open(LEDGER)):
        sys.exit("iteration 2 is already in the ledger")
    led = Ledger(append=True)
    led.add(type="skeptic", tier=2, claims=["G1", "G2", "G2all", "G3"], verdict={"G1": "survives", "G3": "survives",
            "G2": "reword", "G2all": "reword"},
            note="Both arbiters skip the self-conjugate [N/2]; SU(6) [3]+3[2]+6[1bar] has dimension 101 < 133. "
                 "Iteration-1 G2 and G2all verdicts therefore hold for complex irreps only.")
    led.f.close()
    run(claims2, ARB2, "PREREG-2.md", append=True)


def lean_check(sub=None):
    """Lean kernel on lean/Gut.lean. `sub` = (old, new) plants a false statement. None if Lean is not installed."""
    import re, shutil, tempfile
    if not shutil.which("lean"):
        return None
    src = open(os.path.join(HERE, "lean", "Gut.lean")).read()
    if sub:
        assert src.count(sub[0]) == 1
        src = src.replace(*sub)
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "Gut.lean"), "w").write(src)
        p = subprocess.run(["lean", "-DwarningAsError=true", os.path.join(d, "Gut.lean")], text=True,
                           capture_output=True, timeout=TIMEOUT, cwd=HERE)
    used = set(re.findall(r"[A-Za-z.]+", " ".join(re.findall(r"axioms: \[(.*?)\]", p.stdout))))
    return "pass" if p.returncode == 0 and used <= {"propext", "Classical.choice", "Quot.sound"} else "fail"


LEAN_CANARY = ("cost_mixed (N : Int) : cost N 1 (-1) = 2 * N + 16", "cost_mixed (N : Int) : cost N 1 (-1) = 2 * N + 15")


def lean():
    if any(fsha("lean/Gut.lean") in l for l in open(LEDGER)):
        sys.exit("this version of Gut.lean is already in the ledger")
    led = Ledger(append=True)
    for role, sub in (("claim", None), ("canary:false-lemma", LEAN_CANARY)):
        st = dict(kind="G1lean", file="lean/Gut.lean", sha256=fsha("lean/Gut.lean"), planted=sub,
                  theorems=["cost_family", "cost_mixed", "cost_lower", "crossover", "three_index_too_big",
                            "others_bigger"])
        cid = sha(canon(st))[:16]
        led.add(type="proposed", claim_id=cid, problem_id="G1lean", role=role, statement=st,
                prereg_id=fsha("PREREG.md"), tier=3)
        t = time.time()
        v = lean_check(sub) or "unknown"
        ver = subprocess.run(["lean", "--version"], text=True, capture_output=True).stdout.strip()
        led.add(type="verdict", claim_id=cid, tier=1, verdict=v, diagnostic="",
                arbiter=dict(name="Lean", version=ver, config_hash=sha("warningAsError")[:16],
                             wall_time=round(time.time() - t, 2)))
        if sub and v != "fail":
            sys.exit("HALT: Lean canary")
    json.dump(known_from(map(json.loads, open(LEDGER))), open(KNOWN, "w"), indent=1)
    summary()


def run3():
    if any('"kind":"P1"' in l for l in open(LEDGER)):
        sys.exit("iteration 3 is already in the ledger")
    run(claims3, ARB3, "PREREG-3.md", append=True)


def claims4():
    ps = json.load(open(os.path.join(HERE, "proposals_u.json")))
    for c in ps:
        yield "claim", c
    get = lambda k, d: next(c for c in ps if c["kind"] == k and c["delta"] == d and c["xmin"] == "5.034912")
    u1, u2 = get("U1", "0"), get("U2", "0")
    yield "canary:standard-model-alone", dict(u1, cost=0, content=[])
    yield "canary:loose-box-witness", dict(get("U2", "1/2"), delta="0")
    yield "canary:wrong-list", dict(u1, kind="U2")
    yield "canary:not-minimal", dict(u2, kind="U1")
    yield "canary:fractional-charge", dict(u1, cost=22, content=u1["content"] + [[0, 0, 1, "1/6", "S", "0"]])
    yield "canary:too-light", dict(u1, content=[c[:5] + [c[5] + "0" if "/" not in c[5] else "9"] for c in u1["content"]])


def run4():
    if any('"kind":"U1"' in l for l in open(LEDGER)):
        sys.exit("iteration 4 is already in the ledger")
    run(claims4, ARB4, "PREREG-4.md", append=True)


def run3b():
    """The one correction iteration 3 needs: (M,N) = (3,4), where the arbiters beat the generator."""
    c = dict(kind="P1", M=3, N=4, min=27, witness=[[[1, 0], [0, 1, 0], 1], [[0, 2], [0, 0, 0], 1], [[1, 0], [0, 0, 0], 1]])
    if sha(canon(c))[:16] in open(LEDGER).read():
        sys.exit("already in the ledger")
    run(lambda: [("claim:from-counterexample", c)], ARB3, "PREREG-3.md", append=True)


def crosscheck():
    import arbiter_a as a, arbiter_b as b
    k = 0
    for n in range(3, 10):
        for x in a.irreps(n, 3000 if n < 8 else 1000):
            p = tuple(sum(x[i:]) for i in range(n - 1)) + (0,)
            assert a.dim(x) == b.hdim(p, n) and a.anomaly(x) == b.index3(p, n), (n, x)
            k += 1
    print("arbiters agree on dimension and cubic index of", k, "irreps, N = 3..9")


def summary():
    rec = [json.loads(l) for l in open(LEDGER)]
    st = {r["claim_id"]: r for r in rec if r["type"] == "proposed"}
    tab, dis = {}, 0
    for c, p in st.items():
        vs = [r["verdict"] for r in rec if r["type"] == "verdict" and r["claim_id"] == c]
        dis += len(set(vs)) != 1
        key = p["role"].split(":")[0] + " " + p["problem_id"]
        tab.setdefault(key, []).append("/".join(vs))
    for k, v in tab.items():
        print(k, {x: v.count(x) for x in sorted(set(v))})
    print("claims", len(st), "arbiter disagreements", dis, "known", len(known_from(rec)),
          "compute s", round(sum(r["arbiter"]["wall_time"] for r in rec if r["type"] == "verdict"), 1))


def replay():
    prev, rec = "0" * 64, [json.loads(l) for l in open(LEDGER)]
    for r in rec:
        h = r.pop("hash")
        assert r["prev_hash"] == prev and sha(canon(r)) == h, "hash chain broken"
        prev = h
    st = {r["claim_id"]: r["statement"] for r in rec if r["type"] == "proposed"}
    current = False
    for r in rec:
        if r["type"] == "verdict":
            name = r["arbiter"]["name"]
            if name == "Lean":
                c = st[r["claim_id"]]
                if c["sha256"] != fsha(c["file"]):
                    print("superseded Lean file, verdict kept as logged:", r["verdict"])
                    continue
                current = True
                v = lean_check(c["planted"])
                if v is None:
                    print("Lean not installed: its verdict was not rechecked")
                assert v in (None, r["verdict"])
                continue
            paths = dict(KINDS.get(st[r["claim_id"]]["kind"], (ARB,))[0])
            assert r["arbiter"]["version"] == fsha(paths[name])[:16], f"arbiter {name} changed since the run"
            assert arbitrate(paths[name], st[r["claim_id"]])[0] == r["verdict"], r["claim_id"]
    assert current, "Gut.lean has no verdict in the ledger"
    assert known_from(rec) == json.load(open(KNOWN)), "known differs"
    assert all(r["prereg_id"] == fsha(KINDS.get(r["problem_id"], (0, "PREREG.md"))[1]) for r in rec if r["type"] == "proposed"), "prereg changed"
    print("replay ok:", len(rec), "records")
    summary()


if __name__ == "__main__":
    {"run": run, "run2": run2, "run3": run3, "run3b": run3b, "run4": run4, "lean": lean, "replay": replay, "crosscheck": crosscheck}[sys.argv[1]]()
