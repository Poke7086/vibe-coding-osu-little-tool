import tkinter as tk
from tkinter import filedialog, scrolledtext
from collections import defaultdict
import webbrowser, re, os

class App:
    def __init__(self, r):
        r.title("osu!mania RC Checker"); r.geometry("760x785"); self.fp = None; self.pb = {}
        f = tk.Frame(r, pady=6, padx=12); f.pack(fill=tk.X)
        self.c0, (self.v_hp, self.v_od) = self.mk(f, 1, ["HP / OD should not exceed", "/", "."], ["7", "7"])
        self.c1, self.v_sx = self.mk(f, 2, ["Note snappings of consecutive 1/", "and higher should not be used."], ["4"])
        self.c2, self.v_ld = self.mk(f, 3, ["Long notes should be held for at least 1/", "beat."], ["1"])
        self.c7, self.v_hx = self.mk(f, 4, ["Objects should not be placed during a 1/", "long note's hold duration."], ["1"])
        self.c3, self.v_rd = self.mk(f, 5, ["Long note releases should be at least 1/", "beat apart."], ["1"])
        self.c5, (self.v_mcx, self.v_cx) = self.mk(f, 6, ["Avoid using more than", "consecutive 1/", "notes."], ["5", "2"])
        self.c8, self.v_anc = self.mk(f, 7, ["Avoid 1/2 anchors consisting of", "or more notes."], ["3"])
        self.c9, _ = self.mk(f, 8, ["1/4 Jack usage is discouraged."], [])
        self.c6, self.v_stx = self.mk(f, 9, ["Avoid using chords during consecutive 1/", "note patterns."], ["2"])
        self.c10, _ = self.mk(f, 10, ["Chords within 1/4 streams should be at least 1/1 beat apart from each other."], [])
        self.c4, self.v_mc = self.mk(f, 11, ["Avoid chords with more than", "notes."], ["2"])

        bf = tk.Frame(r); bf.pack(pady=4)
        ps = [("Easy",[(1,("7","7")),(1,"4"),(1,"1"),(1,"1"),(1,"1"),(1,("5","2")),(1,"3"),(1,0),(1,"2"),(1,0),(1,"2")]),
              ("Normal",[(1,("7.5","7.5")),(1,"6"),(1,"2"),(1,"2"),(1,"2"),(1,("5","4")),(1,"3"),(1,0),(1,"4"),(1,0),(1,"2")]),
              ("Hard",[(1,("8","8")),(1,"8"),(1,"4"),(0,0),(0,0),(0,0),(1,"5"),(1,0),(1,"6"),(1,0),(1,"3")]),
              ("Insane",[(0,0),(0,0),(0,0),(0,0),(0,0),(0,0),(0,0),(0,0),(1,"8"),(0,0),(0,0)])]
        for n, cfg in ps:
            b = tk.Button(bf, text=n, command=lambda m=n, g=cfg: self.pre(m, g), bg="#E0E0E0", fg="black", font=("Arial",9,"bold"), width=8, relief="raised", bd=2)
            b.pack(side=tk.LEFT, padx=3); self.pb[n] = b

        bf2 = tk.Frame(r); bf2.pack(pady=2)
        tk.Button(bf2, text="Select .osu File", command=self.sel, bg="#607D8B", fg="white", font=("Arial",9,"bold"), padx=10).pack(side=tk.LEFT, padx=4)
        tk.Button(bf2, text="Check", command=self.run, bg="#FF66AA", fg="white", font=("Arial",9,"bold"), padx=14).pack(side=tk.LEFT, padx=4)
        self.lbl = tk.Label(r, text="No file selected", fg="gray", font=("Arial",9)); self.lbl.pack()

        self.out = scrolledtext.ScrolledText(r, font=("Consolas", 10)); self.out.pack(fill=tk.BOTH, expand=True, padx=10, pady=6)
        self.out.tag_config("lnk", foreground="#0066CC", underline=1)
        self.out.tag_bind("lnk", "<Enter>", lambda e: self.out.config(cursor="hand2"))
        self.out.tag_bind("lnk", "<Leave>", lambda e: self.out.config(cursor=""))
        self.out.tag_bind("lnk", "<Button-1>", self.jmp)
        self.pre("Easy", ps[0][1])

    def sel(self):
        p = filedialog.askopenfilename(filetypes=[("osu", "*.osu")])
        if p: self.fp = p; self.lbl.config(text=os.path.basename(p), fg="black")

    def clr(self, *a):
        for b in self.pb.values(): b.config(relief="raised", bd=2, bg="#E0E0E0", fg="black")

    def pre(self, m, cfg):
        self.clr(); self.pb[m].config(relief="sunken", bd=3, bg="#2196F3", fg="white")
        rows = [(self.c0,(self.v_hp,self.v_od)),(self.c1,self.v_sx),(self.c2,self.v_ld),(self.c7,self.v_hx),(self.c3,self.v_rd),(self.c5,(self.v_mcx,self.v_cx)),(self.c8,self.v_anc),(self.c9,None),(self.c6,self.v_stx),(self.c10,None),(self.c4,self.v_mc)]
        for (c, v), (s, val) in zip(rows, cfg):
            c.set(s)
            if val and v: (v[0].set(val[0]), v[1].set(val[1])) if isinstance(v, tuple) else v.set(val)

    def mk(self, p, n, tx, vl):
        r = tk.Frame(p); r.pack(fill=tk.X, pady=1)
        tk.Label(r, text=f"{n}.", font=("Arial",9,"bold"), width=3, anchor="w").pack(side=tk.LEFT)
        c = tk.IntVar(value=1); tk.Checkbutton(r, variable=c, command=self.clr).pack(side=tk.LEFT)
        vs = []
        for i, t in enumerate(tx):
            tk.Label(r, text=t).pack(side=tk.LEFT)
            if i < len(vl):
                v = tk.StringVar(value=vl[i]); e = tk.Entry(r, textvariable=v, width=4, justify="center")
                e.pack(side=tk.LEFT, padx=2); e.bind("<KeyRelease>", self.clr); vs.append(v)
        return c, (vs[0] if len(vs) == 1 else (vs or None))

    def fmt(self, m): return f"{int(m//60000):02d}:{int((m%60000)//1000):02d}:{int(m%1000):03d}"
    def jmp(self, e):
        g = self.out.tag_prevrange("lnk", self.out.index(f"@{e.x},{e.y}") + "+1c")
        if g: ts = self.out.get(*g); self.out.clipboard_clear(); self.out.clipboard_append(ts); webbrowser.open(f"osu://edit/{ts}")
    def ins(self, txt):
        for p in re.split(r"(\d{2}:\d{2}:\d{3})", txt): self.out.insert(tk.END, p, "lnk" if re.match(r"^\d{2}:\d{2}:\d{3}$", p) else "")
    def run(self):
        self.out.delete(1.0, tk.END)
        if not self.fp or not os.path.exists(self.fp): return self.ins("Please select a .osu file first.\n")
        try: mhp, mod, sx, ld, hx, rd, manc, cx, mcx, mc, stx = float(self.v_hp.get()), float(self.v_od.get()), float(self.v_sx.get()), float(self.v_ld.get()), float(self.v_hx.get()), float(self.v_rd.get()), int(self.v_anc.get()), float(self.v_cx.get()), int(self.v_mcx.get()), int(self.v_mc.get()), float(self.v_stx.get())
        except: return self.ins("Invalid number input.\n")

        k, hp, od, tps, objs, sec = 4, 5.0, 5.0, [], [], ""
        for l in open(self.fp, encoding="utf-8", errors="ignore"):
            l = l.strip()
            if not l or l.startswith("//"): continue
            if l.startswith("["): sec = l; continue
            if sec == "[Difficulty]":
                if l.startswith("CircleSize:"): k = int(float(l.split(":")[1]))
                elif l.startswith("HPDrainRate:"): hp = float(l.split(":")[1])
                elif l.startswith("OverallDifficulty:"): od = float(l.split(":")[1])
            elif sec == "[TimingPoints]":
                a = l.split(",")
                if len(a) >= 2 and float(a[1]) > 0 and (len(a) < 7 or int(a[6]) == 1): tps.append((float(a[0]), float(a[1])))
            elif sec == "[HitObjects]":
                a = l.split(",")
                if len(a) >= 5:
                    ln = (int(a[3]) & 128) != 0; st = int(a[2])
                    objs.append({"c": min(max(int(int(a[0])*k/512), 0), k-1) + 1, "s": st, "e": int(a[5].split(":")[0]) if ln and len(a) >= 6 else st, "ln": ln})

        if not tps: return self.ins("Error: No uninherited timing points found.\n")
        tps.sort(); objs.sort(key=lambda x: (x["s"], x["c"])); TOL = 4.0
        bl = lambda t: next((b for tp, b in reversed(tps) if tp <= t + 2), tps[0][1])
        rows = defaultdict(list)
        for o in objs: rows[o["s"]].append(o)
        ts, lns = sorted(rows), [o for o in objs if o["ln"]]
        act = {t: sorted({o["c"] for o in objs if o["s"] == t or (o["ln"] and o["s"] <= t < o["e"] - TOL)}) for t in ts}
        e0, e1, e2, e3, e4, e5, e6, e7, e8, e9, e10 = [], [], [], [], [], [], [], [], [], [], []
        if self.c0.get():
            if hp > mhp: e0.append(f"HP is {hp:g} (max allowed: {mhp:g})")
            if od > mod: e0.append(f"OD is {od:g} (max allowed: {mod:g})")

        for o in lns:
            b, d = bl(o["s"]), o["e"] - o["s"]
            if self.c2.get() and d < b/ld - TOL: e2.append(f"{self.fmt(o['s'])} Col {o['c']} ({d}ms < {b/ld:.0f}ms)")
            if self.c7.get() and abs(d - b/hx) <= TOL:
                for x in objs:
                    if x is not o and ((o["s"]+TOL < x["s"] < o["e"]-TOL) or (x["ln"] and o["s"]+TOL < x["e"] < o["e"]-TOL)):
                        e7.append(f"Col {o['c']} 1/{hx:g} LN ({self.fmt(o['s'])}~{self.fmt(o['e'])}) | Obj Col {x['c']} at {self.fmt(x['s'])}")

        if self.c3.get():
            ends = sorted({o["e"] for o in lns})
            for i in range(len(ends)-1):
                b = bl(ends[i])
                if ends[i+1] - ends[i] < b/rd - TOL: e3.append(f"{self.fmt(ends[i])} & {self.fmt(ends[i+1])} (Gap: {ends[i+1]-ends[i]}ms < {b/rd:.0f}ms)")

        if self.c8.get() or self.c9.get():
            cols = defaultdict(list)
            for o in objs: cols[o["c"]].append(o["s"])
            for col, sts in sorted(cols.items()):
                if self.c9.get():
                    for i in range(len(sts)-1):
                        if abs((sts[i+1]-sts[i]) - bl(sts[i])/4) <= TOL: e9.append(f"{self.fmt(sts[i])} -> {self.fmt(sts[i+1])} Col {col} (1/4 jack)")
                if self.c8.get() and len(sts) >= manc:
                    i = 0
                    while i < len(sts)-1:
                        j, b2 = i+1, bl(sts[i])/2
                        if abs((sts[i+1]-sts[i]) - b2) <= TOL:
                            while j+1 < len(sts) and abs((sts[j+1]-sts[j]) - bl(sts[j])/2) <= TOL: j += 1
                            if (j - i + 1) >= manc: e8.append(f"{self.fmt(sts[i])} ~ {self.fmt(sts[j])} Col {col} ({j-i+1}-note 1/2 anchor)"); i = j; continue
                        i += 1

        ints = [(ts[i], ts[i+1], ts[i+1]-ts[i], bl(ts[i])) for i in range(len(ts)-1)]
        if self.c1.get():
            for i in range(len(ints)-1):
                if ints[i][2] <= ints[i][3]/sx + TOL and ints[i+1][2] <= ints[i+1][3]/sx + TOL: e1.append(f"{self.fmt(ints[i][0])} -> {self.fmt(ints[i][1])} -> {self.fmt(ints[i+1][1])}")

        def chn(div):
            cs, cur = [], []
            for t1, t2, dt, b in ints:
                if abs(dt - b/div) <= TOL: cur = [t1, t2] if not cur else cur + [t2]
                else:
                    if len(cur) >= 3: cs.append(cur)
                    cur = []
            return cs + ([cur] if len(cur) >= 3 else [])

        if self.c5.get():
            for c in chn(cx):
                if len(c) > mcx: e4.append(f"{self.fmt(c[0])} ~ {self.fmt(c[-1])} ({len(c)} consecutive 1/{cx:g} notes)")
        if self.c6.get():
            for c in chn(stx):
                for m in c[1:-1]:
                    if len(rows[m]) > 1: e5.append(f"{self.fmt(m)} ({len(rows[m])}-note chord during consecutive 1/{stx:g} note pattern)")
        if self.c10.get():
            for c in chn(4):
                chds = [t for t in c if len(rows[t]) > 1]
                for i in range(len(chds)-1):
                    if chds[i+1] - chds[i] < bl(chds[i]) - TOL: e10.append(f"{self.fmt(chds[i])} & {self.fmt(chds[i+1])} (Gap: {chds[i+1]-chds[i]}ms < {bl(chds[i]):.0f}ms in 1/4 stream)")
        if self.c4.get():
            for t in ts:
                if len(act[t]) > mc: e6.append(f"{self.fmt(t)} ({len(act[t])} notes/holds: {act[t]})")

        snaps, tot = defaultdict(int), max(len(ints), 1)
        for _, _, dt, b in ints:
            if abs(dt - b) <= TOL: snaps["1/1"] += 1
            elif dt > b + TOL: snaps["1/1 or slower"] += 1
            else:
                m = next((d for d in (2, 3, 4, 6, 8, 12, 16) if abs(dt - b/d) <= TOL), None)
                snaps[f"1/{m}" if m else "Other"] += 1
        r_str = " | ".join(f"{s} {snaps[s]/tot*100:.1f}%" for s in ("1/1 or slower","1/1","1/2","1/3","1/4","1/6","1/8","1/12","1/16","Other") if snaps[s])
        self.ins(f"Keys: {k}K | HP: {hp:g} | OD: {od:g} | Ratio: {r_str}\n(Click blue timestamp to jump to osu! Editor)\n\n")
        rules = [(self.c0.get(),f"1. HP / OD should not exceed {mhp:g} / {mod:g}.",e0),(self.c1.get(),f"2. Note snappings of consecutive 1/{sx:g} and higher should not be used.",e1),(self.c2.get(),f"3. Long notes should be held for at least 1/{ld:g} beat.",e2),(self.c7.get(),f"4. Objects should not be placed during a 1/{hx:g} long note's hold duration.",e7),(self.c3.get(),f"5. Long note releases should be at least 1/{rd:g} beat apart.",e3),(self.c5.get(),f"6. Avoid using more than {mcx} consecutive 1/{cx:g} notes.",e4),(self.c8.get(),f"7. Avoid 1/2 anchors consisting of {manc} or more notes.",e8),(self.c9.get(),"8. 1/4 Jack usage is discouraged.",e9),(self.c6.get(),f"9. Avoid using chords during consecutive 1/{stx:g} note patterns.",e5),(self.c10.get(),"10. Chords within 1/4 streams should be at least 1/1 beat apart from each other.",e10),(self.c4.get(),f"11. Avoid chords with more than {mc} notes.",e6)]
        for a, ttl, err in rules: self.ins(f"[{ttl}] -> {'⏭️ Disabled' if not a else ('✅ Passed' if not err else f'❌ {len(err)} issue(s)')}\n" + "".join(f"  • {i}\n" for i in err) + "\n")

root = tk.Tk(); App(root); root.mainloop()


