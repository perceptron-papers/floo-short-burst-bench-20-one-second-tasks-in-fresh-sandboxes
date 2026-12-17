"""20 short tasks, each in a fresh small Floo sandbox, keep-warm 0.
Times create, a ~1s CPU exec, and terminate. Zero model calls."""
import json, os, statistics, subprocess, time
FLOO = os.path.expanduser("~/.local/bin/floo")
APP = "perceptron-comparisons-1217"
N = 20
CODE = ("import hashlib,time,json\n"
        "t0=time.time(); h=b'x'\n"
        "while time.time()-t0<1.0:\n"
        "    for _ in range(2000): h=hashlib.sha256(h).digest()\n"
        "print(json.dumps({'busy_s':round(time.time()-t0,3),'digest':h.hex()[:16]}))\n")
def run(args, timeout=180):
    t0 = time.perf_counter()
    p = subprocess.run([FLOO, "--json"] + args, capture_output=True, text=True, timeout=timeout)
    return round(time.perf_counter() - t0, 3), p
def pct(vals, q):
    s = sorted(vals); k = (len(s)-1)*q; lo = int(k); hi = min(lo+1, len(s)-1)
    return round(s[lo] + (s[hi]-s[lo])*(k-lo), 3)
def stats(vals):
    return {"n": len(vals), "p50_s": pct(vals, .5), "p95_s": pct(vals, .95),
            "min_s": min(vals), "max_s": max(vals), "mean_s": round(statistics.mean(vals), 3)}
def main():
    _, p = run(["orgs", "list"])
    cur = [o for o in json.loads(p.stdout)["data"]["orgs"] if o["current"]][0]
    assert cur["slug"] == "floo-org", cur["slug"]
    print("active org: floo-org", flush=True)
    rows = []
    for i in range(N):
        t_start = time.perf_counter()
        c_dt, p = run(["sandboxes", "create", "--app", APP, "--size", "small",
                       "--timeout", "600", "--keep-warm", "0", "--tag", "task=shortburst-1217"])
        data = json.loads(p.stdout); assert data.get("success"), data
        sb = data["data"].get("id") or data["data"].get("sandbox_id")
        e_dt, p = run(["sandboxes", "exec", sb, "--", "python3", "-c", CODE])
        out = p.stdout.strip()[-300:]; rc = p.returncode
        t_dt, p = run(["sandboxes", "terminate", "--yes-i-know-this-destroys-data", sb])
        row = {"i": i, "create_s": c_dt, "exec_wall_s": e_dt, "terminate_s": t_dt,
               "total_s": round(time.perf_counter()-t_start, 3), "exec_rc": rc, "stdout": out}
        rows.append(row); print(json.dumps(row), flush=True)
    summary = {k: stats([r[k] for r in rows]) for k in ("create_s","exec_wall_s","terminate_s","total_s")}
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump({"org": "floo-org", "app": APP, "n": N, "rows": rows, "summary": summary},
              open(os.path.join(here, "results.json"), "w"), indent=2)
    print(json.dumps(summary, indent=2))
if __name__ == "__main__":
    main()
