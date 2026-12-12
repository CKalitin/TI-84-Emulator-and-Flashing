"""Emulator tests for UNITCONV (CHBE 344 unit converter).  Run: ./ti84 test programs/chbe344/unitconv

Expected values are the ones printed in the CHBE 344 study guide appendix
("Units, conversions and constants"), checked to the sheet's 3-4 significant figures,
so they don't depend on the factors in gen_unitconv.py.
"""
from ti84emu import decode_list, T_LIST


# (page, item) for each category in the menus
CAT = {"VISCOSITY": (1, 1), "LENGTH": (1, 2), "AREA": (1, 3), "VOLUME": (1, 4),
       "VOL FLOW": (1, 5), "MASS": (1, 6), "MASS FLOW": (2, 1), "MOLES": (2, 2),
       "DENSITY": (2, 3), "PRESSURE": (2, 4), "ENERGY": (2, 5), "POWER": (2, 6),
       "U": (3, 1), "CP": (3, 2), "H": (3, 3), "TEMP": (3, 4), "DTEMP": (3, 5)}


def start(calc, cat):
    page, item = CAT[cat]
    calc.run_program("UNITCONV", settle=0.5)
    for _ in range(page - 1):
        calc.press("K7")          # MORE
        calc.run(1.0)
    calc.press("K%d" % item)
    calc.run(1.5)
    return calc.text()


def convert(calc, cat, frm, to, value, settle=2.0):
    start(calc, cat)
    for s in (str(frm), str(to), str(value)):
        calc.type(s)
        calc.press("ENTER")
        calc.run(1.5)
    calc.run(settle)
    screen = calc.text()
    assert calc.error() is None, screen
    result = decode_list(calc.recv_var(T_LIST, b"\x5dUCV"))[6]
    return screen, result


def close(x, want, sig=3):
    return abs(x - want) <= 0.5 * 10 ** (len(str(int(abs(want)))) - sig) if abs(want) >= 1 \
        else abs(x - want) <= abs(want) * 10 ** (1 - sig)


# Sheet values: (category, from#, to#, value, expected, significant figures)
SHEET = [
    ("VISCOSITY", 2, 1, 1, 0.1, 3),          # 1 P = 0.1 Pa*s
    ("VISCOSITY", 3, 4, 1, 6.72e-4, 3),      # 1 cP = 6.72e-4 lb/(ft*s)
    ("VISCOSITY", 3, 5, 1, 2.42, 3),         # 1 cP = 2.42 lb/(ft*h)
    ("VISCOSITY", 1, 4, 1, 0.672, 3),        # 1 Pa*s = 0.672 lb/(ft*s)
    ("LENGTH", 6, 1, 1, 0.3048, 4),
    ("LENGTH", 7, 3, 1, 25.4, 3),
    ("AREA", 4, 1, 1, 0.0929, 3),
    ("VOLUME", 4, 2, 1, 3.785, 4),           # 1 gal = 3.785 L
    ("VOLUME", 5, 1, 1, 0.02832, 4),
    ("VOLUME", 5, 4, 1, 7.481, 4),           # 1 ft3 = 7.481 gal
    ("VOL FLOW", 5, 1, 1, 6.309e-5, 4),      # 1 gpm
    ("VOL FLOW", 2, 1, 3600, 1, 4),          # m3/h / 3600 = m3/s
    ("MASS", 3, 1, 1, 0.4536, 4),
    ("MOLES", 3, 1, 1, 453.6, 4),
    ("DENSITY", 2, 1, 1, 1000, 4),
    ("DENSITY", 4, 1, 1, 16.02, 4),
    ("DENSITY", 1, 4, 1000, 62.4, 3),        # water 62.4 lb/ft3
    ("PRESSURE", 5, 2, 1, 101.325, 6),
    ("PRESSURE", 5, 6, 1, 14.696, 5),
    ("PRESSURE", 5, 4, 1, 1.01325, 6),
    ("PRESSURE", 6, 2, 1, 6.895, 4),
    ("PRESSURE", 6, 7, 1, 144, 3),           # 1 psi = 144 lbf/ft2
    ("PRESSURE", 10, 1, 1, 0.1, 3),          # 1 dyn/cm2 = 0.1 Pa
    ("PRESSURE", 8, 2, 1, 3.386, 4),         # inHg
    ("PRESSURE", 8, 7, 1, 70.73, 4),
    ("PRESSURE", 8, 6, 1, 0.491, 3),
    ("PRESSURE", 9, 1, 1, 133.3, 4),         # mmHg
    ("PRESSURE", 5, 8, 1, 29.92, 4),
    ("PRESSURE", 5, 9, 1, 760, 3),
    ("ENERGY", 3, 2, 1, 1.055, 4),
    ("ENERGY", 4, 2, 1, 3600, 4),
    ("POWER", 3, 1, 1, 745.7, 4),
    ("POWER", 4, 1, 1, 0.2931, 4),
    ("POWER", 5, 1, 3.6, 1, 4),              # kJ/h / 3.6 = W
    ("U", 3, 1, 1, 5.678, 4),
    ("CP", 3, 2, 1, 4.187, 4),
    ("H", 3, 2, 1, 2.326, 4),
    ("TEMP", 2, 1, 212, 100, 6),
    ("TEMP", 1, 2, 100, 212, 6),
    ("TEMP", 1, 3, 25, 298.15, 6),
    ("TEMP", 2, 4, 32, 491.67, 6),           # degR = degF + 459.67
    ("TEMP", 3, 2, 0, -459.67, 6),
    ("TEMP", 4, 1, 0, -273.15, 6),
    ("DTEMP", 3, 2, 18, 10, 6),              # dT_F = 1.8 dT_C
    ("DTEMP", 2, 4, 10, 18, 6),
]


def _check(calc, row):
    cat, frm, to, val, want, sig = row
    screen, got = convert(calc, cat, frm, to, val)
    assert close(got, want, sig), (row, got, screen)
    return screen, got


def test_sheet_values(calc):
    bad = []
    for row in SHEET:
        try:
            _check(calc, row)
        except AssertionError as e:
            bad.append(str(e))
    assert not bad, "\n".join(bad)


def test_result_screen(calc):
    screen, got = convert(calc, "PRESSURE", 5, 6, 1)
    # value, from-unit, "=", result, to-unit
    i = screen.index("=")
    assert screen[i - 2].strip() == "1" and screen[i - 1].strip() == "ATM", screen
    assert screen[i + 1].strip().startswith("14.69") and screen[i + 2].strip() == "PSI", screen


def test_two_digit_unit_name(calc):
    screen, got = convert(calc, "PRESSURE", 10, 1, 10)
    assert abs(got - 1) < 1e-12, (got, screen)
    assert "DYN" in screen and "PA" in screen, screen


def test_table_shown(calc):
    s = start(calc, "PRESSURE")
    assert s[0].startswith("1 PA") and "2 KPA" in s[0], s
    assert s[4].startswith("9 MMHG") and "10 DYN" in s[4], s
    assert "FROM?" in s[5], s


def test_bad_unit_number_reasked(calc):
    start(calc, "LENGTH")
    for s in ("9", "1"):           # 9 is not a length unit
        calc.type(s)
        calc.press("ENTER")
        calc.run(1.5)
    s = calc.text()
    assert calc.error() is None, s
    assert "FROM?" in s[-1] or "FROM?" in "".join(s[-2:]), s


def test_empty_and_expression_input(calc):
    start(calc, "LENGTH")
    calc.press("ENTER")            # empty FROM -> asked again
    calc.run(1.5)
    for s in ("6", "1", "2*3"):    # 6 ft -> m
        calc.type(s)
        calc.press("ENTER")
        calc.run(1.5)
    calc.run(2)
    got = decode_list(calc.recv_var(T_LIST, b"\x5dUCV"))[6]
    assert abs(got - 1.8288) < 1e-9, (got, calc.text())


def test_negative_temperature(calc):
    screen, got = convert(calc, "TEMP", 1, 2, "~40")
    assert abs(got + 40) < 1e-9, (got, screen)


def open_constants(calc, item):
    calc.run_program("UNITCONV", settle=0.5)
    for k in ("K7", "K7", "K6", "K%d" % item):   # MORE, MORE, CONSTANTS, item
        calc.press(k)
        calc.run(1.0)
    calc.run(1.0)
    s = calc.text()
    assert calc.error() is None, s
    return s


def test_constants_g(calc):
    s = open_constants(calc, 1)
    assert s[:5] == ["G=9.80665 M/S2", " =32.174 FT/S2", "GC=32.174", "LBM*FT/(LBF*S2)",
                     "AIR=28.97 G/MOL"], s


def test_constants_r_si(calc):
    s = open_constants(calc, 2)
    assert s[:4] == ["R=8.31446", "  J/(MOL*K)", "R=.082057", "  L*ATM/(MOL*K)"], s


def test_constants_r_us(calc):
    s = open_constants(calc, 3)
    assert s[:5] == ["R=10.7316", "  PSI*FT3", "  /(LBMOL*R)", "R=1.98588", "  BTU/(LBMOL*R)"], s


def test_constants_back(calc):
    s = open_constants(calc, 4)
    assert s[0].strip() == "UNITS 3/3", s


def test_quit(calc):
    calc.run_program("UNITCONV", settle=0.5)
    calc.press("K7")
    calc.run(1.0)
    calc.press("K7")
    calc.run(1.0)
    calc.press("K7")               # QUIT
    calc.run(1.5)
    assert calc.error() is None, calc.text()
    assert "Done" in "".join(calc.text()) or "DONE" in "".join(calc.text()).upper(), calc.text()
