"""Generate UNITCONV.bas from the unit table below.  Run: venv/bin/python programs/chbe344/unitconv/gen_unitconv.py

Units come from the CHBE 344 study guide appendix "Units, conversions and constants",
plus a few neighbours used in the course (mass flow, moles, kW, kcal).  Every factor is
"how many SI base units one of this unit is", from exact definitions where they exist
(ft = 0.3048 m, lb = 0.45359237 kg, gal = 231 in^3, Btu_IT = 1055.05585262 J, ...),
so any unit converts to any other in its category: out = value * f[from] / f[to].
"""
import os

FT, IN, LB, GAL = 0.3048, 0.0254, 0.45359237, 231 * 0.0254 ** 3
BTU, LBF, ATM = 1055.05585262, 4.4482216152605, 101325.0

# (menu label, Lbl, entry width 8 = two per line or 16 = one per line, [(name, factor)])
CATS = [
    ("VISCOSITY", "V", 16, [("PA*S", 1), ("P (POISE)", 0.1), ("CP", 1e-3),
                            ("LB/(FT*S)", LB / FT), ("LB/(FT*H)", LB / FT / 3600),
                            ("LBF*S/FT2", LBF / FT ** 2)]),
    ("LENGTH", "L", 8, [("M", 1), ("CM", 1e-2), ("MM", 1e-3), ("UM", 1e-6), ("KM", 1e3),
                        ("FT", FT), ("IN", IN)]),
    ("AREA", "A", 8, [("M2", 1), ("CM2", 1e-4), ("MM2", 1e-6), ("FT2", FT ** 2), ("IN2", IN ** 2)]),
    ("VOLUME", "VO", 8, [("M3", 1), ("L", 1e-3), ("CM3", 1e-6), ("GAL", GAL), ("FT3", FT ** 3),
                         ("IN3", IN ** 3)]),
    ("VOL FLOW", "Q", 8, [("M3/S", 1), ("M3/H", 1 / 3600), ("L/S", 1e-3), ("L/MIN", 1e-3 / 60),
                          ("GPM", GAL / 60), ("FT3/S", FT ** 3), ("CFM", FT ** 3 / 60)]),
    ("MASS", "MA", 8, [("KG", 1), ("G", 1e-3), ("LB", LB), ("TONNE", 1e3)]),
    ("MASS FLOW", "MF", 8, [("KG/S", 1), ("KG/H", 1 / 3600), ("LB/S", LB), ("LB/H", LB / 3600),
                            ("G/S", 1e-3), ("KG/MN", 1 / 60)]),
    ("MOLES", "MO", 8, [("MOL", 1), ("KMOL", 1e3), ("LBMOL", LB * 1e3)]),
    ("DENSITY", "D", 16, [("KG/M3", 1), ("G/CM3", 1e3), ("G/L", 1), ("LB/FT3", LB / FT ** 3),
                          ("LB/GAL", LB / GAL)]),
    ("PRESSURE", "P", 8, [("PA", 1), ("KPA", 1e3), ("MPA", 1e6), ("BAR", 1e5), ("ATM", ATM),
                          ("PSI", LBF / IN ** 2), ("PSF", LBF / FT ** 2),
                          ("INHG", 3386.389), ("MMHG", ATM / 760), ("DYN", 0.1)]),
    ("ENERGY", "E", 8, [("J", 1), ("KJ", 1e3), ("BTU", BTU), ("KWH", 3.6e6), ("CAL", 4.184),
                        ("KCAL", 4184)]),
    ("POWER", "PW", 8, [("W", 1), ("KW", 1e3), ("HP", 550 * FT * LBF), ("BTU/H", BTU / 3600),
                        ("KJ/H", 1 / 3.6), ("BTU/S", BTU)]),
    ("HEAT TRANS U", "U", 16, [("W/(M2*K)", 1), ("KW/(M2*K)", 1e3),
                               ("BTU/(H*FT2*F)", BTU / 3600 / FT ** 2 * 1.8)]),
    ("SPEC HEAT CP", "CP", 16, [("J/(KG*K)", 1), ("KJ/(KG*K)", 1e3), ("BTU/(LB*F)", BTU / LB * 1.8),
                                ("CAL/(G*C)", 4184)]),
    ("ENTHALPY H", "H", 16, [("J/KG", 1), ("KJ/KG", 1e3), ("BTU/LB", BTU / LB)]),
    ("TEMPERATURE", "T", 8, [("C", None), ("F", None), ("K", None), ("R", None)]),
    ("TEMP DIFF", "DT", 8, [("K", 1), ("C", 1), ("F", 1 / 1.8), ("R", 1 / 1.8)]),
]
TEMP_CAT = [c[0] for c in CATS].index("TEMPERATURE") + 1   # stored as ʟUCV(1)

MENU_PAGES = [CATS[0:6], CATS[6:12], CATS[12:17]]


def num(x):
    """TI-BASIC literal with 10 significant digits (ᴇ for powers of ten)."""
    s = "%.10g" % x
    if "e" in s:
        m, e = s.split("e")
        s = "%sᴇ%s" % (m, int(e))
    s = s.replace("-", "⁻")
    if s.startswith("0."):
        s = s[1:]
    return s


def table(w, units):
    """Fixed-width unit table: entries 'n NAME' padded to w, total a multiple of 16."""
    out = ""
    for i, (name, _) in enumerate(units, 1):
        e = "%d %s" % (i, name)
        assert len(e) <= w - 1, (e, w)   # the last column of each 16-char line is never shown
        out += e.ljust(w)
    out += " " * (-len(out) % 16)
    return out


def build():
    L = ["ClrHome"]
    for p, page in enumerate(MENU_PAGES, 1):
        items = []
        for label, lbl, _, _ in page:
            items += ['"%s"' % label, lbl]
        if p < len(MENU_PAGES):
            items += ['"MORE"', "M%d" % (p + 1)]
        else:
            items += ['"CONSTANTS"', "K", '"QUIT"', "X"]
        assert len(items) <= 14, page
        L += ["Lbl M%d" % p, 'Menu("UNITS %d/%d",%s)' % (p, len(MENU_PAGES), ",".join(items))]
    for ci, (label, lbl, w, units) in enumerate(CATS, 1):
        t = table(w, units)
        L += ["Lbl %s" % lbl,
              '"%s"→Str9' % t,
              "{%d,%d,%d,0,0,0,0}→ʟUCV" % (ci, len(units), w)]
        if units[0][1] is None:
            L.append("{1}→ʟUC")
        else:
            L.append("{%s}→ʟUC" % ",".join(num(f) for _, f in units))
        L.append("Goto Z")
    L += [
        # unit table: up to 6 lines of 15 chars (column 16 is never written, so no wrap)
        "Lbl Z",
        "ClrHome",
    ]
    for k in range(6):
        cond = "" if k == 0 else "If length(Str9)>%d\n" % (16 * k)
        L.append(cond + "Disp sub(Str9,%d,15)" % (16 * k + 1))
    L += [
        "Repeat ʟUCV(4)≥1 and ʟUCV(4)≤ʟUCV(2) and not(fPart(ʟUCV(4))) and ʟUCV(5)≥1 and ʟUCV(5)≤ʟUCV(2) and not(fPart(ʟUCV(5)))",
        'Input "FROM? ",Str0',
        'If not(length(Str0))',
        '"0"→Str0',
        "expr(Str0)→ʟUCV(4)",
        'Input "TO? ",Str0',
        'If not(length(Str0))',
        '"0"→Str0',
        "expr(Str0)→ʟUCV(5)",
        "End",
        'Input "VALUE? ",Str0',
        'If not(length(Str0))',
        '"0"→Str0',
        "expr(Str0)→ʟUCV(6)",
        "If ʟUCV(1)=%d" % TEMP_CAT,
        "Then",
        # to Celsius, then out of Celsius
        "ʟUCV(6)→ʟUCV(7)",
        "If ʟUCV(4)=2",
        "(ʟUCV(6)-32)/1.8→ʟUCV(7)",
        "If ʟUCV(4)=3",
        "ʟUCV(6)-273.15→ʟUCV(7)",
        "If ʟUCV(4)=4",
        "ʟUCV(6)/1.8-273.15→ʟUCV(7)",
        "If ʟUCV(5)=2",
        "1.8ʟUCV(7)+32→ʟUCV(7)",
        "If ʟUCV(5)=3",
        "ʟUCV(7)+273.15→ʟUCV(7)",
        "If ʟUCV(5)=4",
        "1.8(ʟUCV(7)+273.15)→ʟUCV(7)",
        "Else",
        "ʟUCV(6)ʟUC(ʟUCV(4))/ʟUC(ʟUCV(5))→ʟUCV(7)",
        "End",
        # result: value, from-unit, =, result, to-unit (names without their 'n ' prefix)
        "ClrHome",
        "Disp ʟUCV(6),sub(Str9,ʟUCV(3)(ʟUCV(4)-1)+3+(ʟUCV(4)≥10),ʟUCV(3)-3-(ʟUCV(4)≥10))",
        'Disp "="',
        "Disp ʟUCV(7),sub(Str9,ʟUCV(3)(ʟUCV(5)-1)+3+(ʟUCV(5)≥10),ʟUCV(3)-3-(ʟUCV(5)≥10))",
        "Stop",
        # constants: one screen each (at most 5 lines: a 6-line screen plus "Done" and the
        # cursor fills the LCD, and the emulator then shows it shifted 2 px with the top
        # line cut off), picked from a menu instead of Pause pages
        "Lbl K",
        'Menu("CONSTANTS","G, GC, AIR M",KG,"R, SI UNITS",KR,"R, US UNITS",KU,"BACK",M3)',
        "Lbl KG",
        "ClrHome",
        'Disp "G=9.80665 M/S2"," =32.174 FT/S2","GC=32.174","LBM*FT/(LBF*S2)","AIR=28.97 G/MOL"',
        "Stop",
        "Lbl KR",
        "ClrHome",
        'Disp "R=8.31446","  J/(MOL*K)","R=.082057","  L*ATM/(MOL*K)"',
        "Stop",
        "Lbl KU",
        "ClrHome",
        'Disp "R=10.7316","  PSI*FT3","  /(LBMOL*R)","R=1.98588","  BTU/(LBMOL*R)"',
        "Stop",
        "Lbl X",
        "ClrHome",
    ]
    for line in L:
        for lit in line.split('"')[1::2]:
            assert len(lit) <= 15 or "Str9" in line, ("Disp text over 15 chars wraps", lit)
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "UNITCONV.bas"), "w") as f:
        f.write(build())
    print("wrote UNITCONV.bas")
