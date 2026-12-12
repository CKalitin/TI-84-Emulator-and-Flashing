"""Generate PROPS.bas from the handout tables in air.txt, water.txt, oil.txt.
Run: venv/bin/python programs/mech375/props/gen_props.py

PROPS linearly interpolates the MECH 375 final-exam handout property tables
(air at 1 atm p.9, saturated water p.10, unused engine oil p.10) and shows every
property in SI.  The tables are stored in the program with the handout's own scaled
numbers (e.g. mu*1e7) and scaled to SI when a value is computed.

How the program interpolates (one fluid, W columns per row, table flattened row by row
into the list LPRP when the fluid is picked):
  theta = W*(r-1) for the row r with T_r <= T <= T_(r+1)   (While loop, steps of W)
  F = (T - T_r)/(T_(r+1) - T_r), kept in LPRP(1) (T_1 is not needed after that)
  value(col j) = LPRP(theta+j) + F*(LPRP(theta+W+j) - LPRP(theta+j))
At a table row F = 0 (or F = 1 at the last row), so the row value comes back exactly.
Outside the table range it says OUT OF RANGE and does not extrapolate.

Variables it writes (documented in README.md): T (K), M mu, N nu, K k, C cp, P Pr,
R rho, A alpha, B beta, all SI; theta and the list LPRP are its own scratch
(LPRP is deleted on QUIT).
"""
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    rows = []
    with open(os.path.join(HERE, name + ".txt")) as f:
        for line in f:
            if line.strip() and not line.startswith("#"):
                rows.append([s for s in line.split()])
    return rows


def lit(s):
    """Table number as written in the handout -> TI-BASIC literal."""
    if s == "nan":
        return "0"
    x = float(s)
    out = s
    if "." in out:
        out = out.rstrip("0").rstrip(".") if "." in out else out
    if out.startswith("-"):
        out = "⁻" + out[1:]
    if out.startswith("0."):
        out = out[1:]
    if out.startswith("⁻0."):
        out = "⁻" + out[2:]
    assert abs(float(out.replace("⁻", "-")) - x) < 1e-12, (s, out)
    return out or "0"


# Fluids: (menu name, Lbl, table, Tmin text, Tmax text, pages)
# A page entry is (label, var or None, expression); expressions use I(j) = interpolated
# column j (1-based, column 1 = T) and may use vars assigned earlier.
FLUIDS = [
    ("AIR", "A", "air", [
        [("MU=", "M", "1ᴇ⁻7*I(4)"), ("NU=", "N", "1ᴇ⁻6*I(5)"),
         ("K=", "K", "1ᴇ⁻3*I(6)"), ("CP=", "C", "1000*I(3)")],
        [("PR=", "P", "I(8)"), ("RHO=", "R", "I(2)"),
         ("ALF=", "A", "1ᴇ⁻6*I(7)"), ("B1/T=", "B", "1/T")],
    ]),
    ("WATER", "W", "water", [
        [("MU=", "M", "1ᴇ⁻6*I(8)"), ("NU=", "N", "1ᴇ⁻9*I(8)*I(3)"),
         ("K=", "K", "1ᴇ⁻3*I(10)"), ("CP=", "C", "1000*I(6)")],
        [("PR=", "P", "I(12)"), ("RHO=", "R", "1000/I(3)"),
         ("ALF=", "A", "K/(R*C)"), ("BET=", "B", "1ᴇ⁻6*I(15)")],
        [("HFG=", None, "1000*I(5)"), ("PSAT=", None, "1ᴇ5*I(2)"),
         ("SIG=", None, "1ᴇ⁻3*I(14)"), ("VG=", None, "I(4)")],
        [("MUG=", None, "1ᴇ⁻6*I(9)"), ("KG=", None, "1ᴇ⁻3*I(11)"),
         ("CPG=", None, "1000*I(7)"), ("PRG=", None, "I(13)")],
    ]),
    ("OIL", "O", "oil", [
        [("MU=", "M", ".01*I(4)"), ("NU=", "N", "1ᴇ⁻6*I(5)"),
         ("K=", "K", "1ᴇ⁻3*I(6)"), ("CP=", "C", "1000*I(3)")],
        [("PR=", "P", "I(8)"), ("RHO=", "R", "I(2)"),
         ("ALF=", "A", "1ᴇ⁻7*I(7)"), ("BET=", "B", "1ᴇ⁻3*I(9)")],
    ]),
]

CHUNK = 7   # table intervals per stored chunk

# 5 significant figures of Ans, for display only (stored variables keep full precision)
SIG5 = "round(Ans/10^(int(log(abs(Ans)+not(Ans)))),4)*10^(int(log(abs(Ans)+not(Ans))))"


def build():
    L = ["Lbl M",
         'Menu("PROPS (TABLES)","AIR    T IN K",A1,"AIR    T IN C",A2,"WATER  T IN K",W1,'
         '"WATER  T IN C",W2,"OIL    T IN K",O1,"OIL    T IN C",O2,"QUIT",Q)']
    for name, lbl, tab, pages in FLUIDS:
        rows = load(tab)
        W = len(rows[0])
        assert all(len(r) == W for r in rows), tab
        tmin, tmax = rows[0][0], rows[-1][0]
        # Chunks of CHUNK intervals that share their boundary row, so a lookup only
        # builds ~8 rows in RAM (the whole water table as one literal needs ~8 KB free).
        cuts = list(range(0, len(rows) - 1, CHUNK)) + [len(rows) - 1]
        chunks = [rows[a:b + 1] for a, b in zip(cuts, cuts[1:])]

        def I(j):
            return "(ʟPRP(θ+%d)+ʟPRP(1)(ʟPRP(θ+%d)-ʟPRP(θ+%d)))" % (j, W + j, j)

        L += ["Lbl %s1" % lbl, "0→θ", "Goto %s" % lbl,
              "Lbl %s2" % lbl, "1→θ",
              "Lbl %s" % lbl,
              "ClrHome",
              'Disp "%s","%s TO %s K"' % (name, lit(tmin), lit(tmax)),
              "If θ",
              'Input "T (C)=",T',
              "If not(θ)",
              'Input "T (K)=",T',
              "If θ",
              "T+273.15→T",
              "If T<%s or T>%s" % (lit(tmin), lit(tmax)),
              "Goto %sR" % lbl,
        ]
        for i, ch in enumerate(chunks):
            lo, hi = ch[0][0], ch[-1][0]
            cond = []
            if i > 0:
                cond.append("T>%s" % lit(lo))
            if i < len(chunks) - 1:
                cond.append("T≤%s" % lit(hi))
            flat = ",".join(lit(v) for r in ch for v in r)
            if cond:
                L.append("If " + " and ".join(cond))
            L.append("{%s}→ʟPRP" % flat)
        L += [
              "0→θ",
              "While T>ʟPRP(θ+%d)" % (W + 1),
              "θ+%d→θ" % W,
              "End",
              "(T-ʟPRP(θ+1))/(ʟPRP(θ+%d)-ʟPRP(θ+1))→ʟPRP(1)" % (W + 1)]
        # compute every stored variable first (so all are set even if he breaks out)
        for page in pages:
            for label, var, expr in page:
                if var:
                    e = expr
                    for j in range(W, 0, -1):
                        e = e.replace("I(%d)" % j, I(j))
                    L.append("%s→%s" % (e, var))
        if name == "WATER":
            # beta_f is blank at 430 K in the handout: no value above 420 K
            L += ["If T>420", "0→B"]
        n = len(pages)
        for p, page in enumerate(pages, 1):
            L.append("ClrHome")
            if p == 1:
                L += ['Output(1,1,"%s T=")' % name, "T", "Output(1,%d,%s)" % (len(name) + 4, SIG5),
                      'Output(1,15,"K")']   # column 16 is under Pause's busy indicator
            else:
                L.append('Output(1,1,"%s %d/%d")' % (name, p, n))
            for r, (label, var, expr) in enumerate(page, 2):
                if var:
                    L.append(var)
                else:
                    e = expr
                    for j in range(W, 0, -1):
                        e = e.replace("I(%d)" % j, I(j))
                    L.append(e)
                L.append('Output(%d,1,"%s")' % (r, label))
                if name == "WATER" and var == "B":
                    L += ["If T>420", "Then", 'Output(%d,%d,"N/A >420K")' % (r, len(label) + 1),
                          "Else", "B", "Output(%d,%d,%s)" % (r, len(label) + 1, SIG5), "End"]
                else:
                    L.append("Output(%d,%d,%s)" % (r, len(label) + 1, SIG5))
            L.append("Pause ")
        L.append("Goto M")
        L += ["Lbl %sR" % lbl, "ClrHome", 'Disp "OUT OF RANGE","%s TABLE:","%s TO %s K"' % (name, lit(tmin), lit(tmax)),
              "Pause ", "Goto M"]
    L += ["Lbl Q", "DelVar ʟPRP", "ClrHome"]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    src = build()
    with open(os.path.join(HERE, "PROPS.bas"), "w", encoding="utf-8") as f:
        f.write(src)
    print("wrote PROPS.bas, %d lines, %d chars" % (src.count("\n"), len(src)))
