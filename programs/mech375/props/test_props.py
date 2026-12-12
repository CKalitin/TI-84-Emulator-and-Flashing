"""Emulator tests for PROPS (MECH 375 handout property tables).  Run: ./ti84 test programs/mech375/props

GOLDEN values were interpolated by hand from the handout tables during tutoring
(independent of air.txt/water.txt/oil.txt).  The sweep tests compare every stored
variable with a plain-Python interpolation on the transcribed tables.
"""
import math
import os

from ti84emu import decode_real, T_REAL, T_LIST

HERE = os.path.dirname(os.path.abspath(__file__))
MENU = {("AIR", "K"): "K1", ("AIR", "C"): "K2", ("WATER", "K"): "K3", ("WATER", "C"): "K4",
        ("OIL", "K"): "K5", ("OIL", "C"): "K6"}


def tin(x):
    """Number -> keystrokes (~ is the negative sign)."""
    return ("%.10g" % x).replace("-", "~")


def finish(calc):
    """Page through to the menu and QUIT, so the next run starts from the home screen."""
    for _ in range(6):
        if calc.text()[0] == "PROPS (TABLES)":
            break
        calc.press("ENTER")
        calc.run(1.5)
    assert calc.text()[0] == "PROPS (TABLES)", calc.text()
    calc.press("K7")
    calc.run(1.0)
    assert calc.error() is None, calc.text()


def lookup(calc, fluid, t, unit="K"):
    """Pick fluid, enter T; returns page-1 screen and the stored variables."""
    calc.run_program("PROPS", settle=0.5)
    calc.press(MENU[(fluid, unit)])
    calc.run(1.0)
    calc.type(tin(t))
    calc.press("ENTER")
    calc.run(3.0)
    screen = calc.text()
    assert calc.error() is None, screen
    v = {n: decode_real(calc.recv_var(T_REAL, n.encode())) for n in "TMNKCPRAB"}
    return screen, v


def close(x, want, digits):
    """x matches `want` to within one unit in want's last written digit
    (the hand values were sometimes rounded, sometimes truncated)."""
    return abs(x - want) <= 1.0001 * 10 ** (math.floor(math.log10(abs(want))) - digits + 1)


def sig(want):
    """Significant figures as written in a golden value string."""
    s = want.lower().split("e")[0].replace("-", "").replace(".", "").lstrip("0")
    return len(s)


def check(v, gold):
    bad = []
    for var, want in gold.items():
        if not close(v[var], float(want), sig(want)):
            bad.append("%s=%r want %s" % (var, v[var], want))
    assert not bad, bad


# ---- golden values (hand-checked)
def test_oil_335_65(calc):
    _, v = lookup(calc, "OIL", 335.65)
    check(v, {"M": "0.0663675", "K": "0.13987", "C": "2058.165", "P": "972.22", "R": "862.4665"})


def test_oil_300_71449(calc):
    _, v = lookup(calc, "OIL", 300.71449)
    check(v, {"M": "0.469352", "K": "0.145", "C": "1912.0008", "P": "6185.65"})


def test_water_313_15(calc):
    _, v = lookup(calc, "WATER", 313.15)
    check(v, {"M": "654.68e-6", "P": "4.3302", "C": "4178.63"})


def test_water_323_15_celsius(calc):
    screen, v = lookup(calc, "WATER", 50, "C")
    assert abs(v["T"] - 323.15) < 1e-9, v
    check(v, {"M": "546.13e-6", "K": "0.64315", "C": "4181.26", "P": "3.5495"})
    assert screen[0].startswith("WATER T=323.15"), screen


def test_water_333_15(calc):
    _, v = lookup(calc, "WATER", 333.15)
    check(v, {"M": "466.32e-6", "K": "0.65378", "P": "2.9799"})


# Air hand values: the temperatures were not recorded; found from the table
# (each one reproduces nu, k and Pr together).
def test_air_313(calc):
    _, v = lookup(calc, "AIR", 313)
    check(v, {"N": "17.1978e-6", "K": "0.027262", "P": "0.70518"})


def test_air_296_sphere(calc):
    _, v = lookup(calc, "AIR", 296)
    check(v, {"N": "15.534e-6", "K": "0.02598", "P": "0.708"})


def test_air_343_steam_pipe_film(calc):
    _, v = lookup(calc, "AIR", 343)     # film (120+20)/2 = 70 C, rounded to 343 K by hand
    check(v, {"N": "20.22e-6", "K": "0.02948", "P": "0.701"})


# ---- sweep against plain-Python interpolation on the transcribed tables
def table(name):
    rows = []
    for line in open(os.path.join(HERE, name + ".txt")):
        if line.strip() and not line.startswith("#"):
            rows.append([float(x) for x in line.split()])
    return rows


def interp(rows, t, j):
    """Plain linear interpolation in column j (numpy.interp without numpy)."""
    for a, b in zip(rows, rows[1:]):
        if a[0] <= t <= b[0]:
            return a[j] + (t - a[0]) / (b[0] - a[0]) * (b[j] - a[j])
    raise ValueError(t)


def ref(fluid, t):
    if fluid == "AIR":
        a = table("air")
        f = lambda j: interp(a, t, j)
        return {"M": 1e-7 * f(3), "N": 1e-6 * f(4), "K": 1e-3 * f(5), "C": 1e3 * f(2),
                "P": f(7), "R": f(1), "A": 1e-6 * f(6), "B": 1 / t}
    if fluid == "OIL":
        a = table("oil")
        f = lambda j: interp(a, t, j)
        return {"M": 1e-2 * f(3), "N": 1e-6 * f(4), "K": 1e-3 * f(5), "C": 1e3 * f(2),
                "P": f(7), "R": f(1), "A": 1e-7 * f(6), "B": 1e-3 * f(8)}
    a = table("water")
    f = lambda j: interp(a, t, j)
    mu, vf, k, cp = 1e-6 * f(7), 1e-3 * f(2), 1e-3 * f(9), 1e3 * f(5)
    b = 0.0 if t > 420 else 1e-6 * f(14)
    return {"M": mu, "N": mu * vf, "K": k, "C": cp, "P": f(11), "R": 1 / vf,
            "A": k * vf / cp, "B": b}


def sweep(calc, fluid, temps):
    bad = []
    for t in temps:
        _, v = lookup(calc, fluid, t)
        finish(calc)
        want = ref(fluid, t)
        for var, w in want.items():
            if abs(v[var] - w) > 1e-9 * max(abs(w), 1e-30):
                bad.append("%s T=%g %s=%r want %r" % (fluid, t, var, v[var], w))
    assert not bad, bad


def test_sweep_air(calc):
    sweep(calc, "AIR", [100, 123.4, 300, 333.3, 777, 1450, 2999.9, 3000])


def test_sweep_water(calc):
    sweep(calc, "WATER", [273.15, 277.7, 299.99, 373.15, 401, 425, 430])


def test_sweep_oil(calc):
    sweep(calc, "OIL", [273, 275.5, 314.2, 365, 429.9, 430])


def same(a, b):
    return all(abs(x - y) <= 1e-12 * abs(y) for x, y in zip(a, b))


def test_table_rows_exact(calc):
    """At a table row the handout's row comes back (to float precision)."""
    _, v = lookup(calc, "OIL", 330)
    finish(calc)
    assert same((v["M"], v["N"], v["K"], v["C"], v["P"]), (0.0836, 96.6e-6, 0.141, 2035, 1205)), v
    _, v = lookup(calc, "AIR", 350)
    assert same((v["M"], v["N"], v["K"], v["P"]), (208.2e-7, 20.92e-6, 0.030, 0.700)), v


# ---- range, screens, paging, quit
def out_of_range(calc, fluid, t, unit="K"):
    calc.run_program("PROPS", settle=0.5)
    calc.press(MENU[(fluid, unit)])
    calc.run(1.0)
    calc.type(tin(t))
    calc.press("ENTER")
    calc.run(2.0)
    screen = calc.text()
    assert calc.error() is None, screen
    assert "OUT OF RANGE" in screen, screen
    finish(calc)
    return screen


def test_out_of_range(calc):
    assert "100 TO 3000 K" in out_of_range(calc, "AIR", 99.9)
    out_of_range(calc, "AIR", 3000.1)
    assert "273.15 TO 430 K" in out_of_range(calc, "WATER", -0.01, "C")   # 0 C = 273.15 K is the lower limit
    out_of_range(calc, "WATER", 431)
    out_of_range(calc, "OIL", -1, "C")
    out_of_range(calc, "OIL", 157, "C")


def test_water_0c_is_in_range(calc):
    _, v = lookup(calc, "WATER", 0.0, "C")
    assert v["M"] == 1750e-6, v


def page(calc):
    calc.press("ENTER")
    calc.run(1.5)
    s = calc.text()
    assert calc.error() is None, s
    return s


def test_water_pages(calc):
    p1, v = lookup(calc, "WATER", 425)
    assert p1[0].startswith("WATER T=425"), p1
    assert [l.split("=")[0] for l in p1[1:5]] == ["MU", "NU", "K", "CP"], p1
    assert p1[1] == "MU=1.79ᴇ⁻4", p1
    p2 = page(calc)
    assert p2[0] == "WATER 2/4" and [l.split("=")[0] for l in p2[1:5]] == ["PR", "RHO", "ALF", "BET"], p2
    assert p2[4] == "BET=N/A >420K" and v["B"] == 0, p2
    p3 = page(calc)
    assert [l.split("=")[0] for l in p3[1:5]] == ["HFG", "PSAT", "SIG", "VG"], p3
    assert p3[1] == "HFG=2107000" and p3[2] == "PSAT=503450", p3
    p4 = page(calc)
    assert [l.split("=")[0] for l in p4[1:5]] == ["MUG", "KG", "CPG", "PRG"], p4
    assert p4[4] == "PRG=1.0875", p4
    menu = page(calc)
    assert menu[0] == "PROPS (TABLES)", menu


def test_air_oil_pages(calc):
    p1, _ = lookup(calc, "AIR", 300)
    assert p1[:5] == ["AIR T=300     K", "MU=1.846ᴇ⁻5", "NU=1.589ᴇ⁻5", "K=.0263", "CP=1007"], p1
    p2 = page(calc)
    assert p2[:5] == ["AIR 2/2", "PR=.707", "RHO=1.1614", "ALF=2.25ᴇ⁻5", "B1/T=.0033333"], p2
    assert page(calc)[0] == "PROPS (TABLES)"
    finish(calc)
    p1, _ = lookup(calc, "OIL", 400)
    assert p1[:5] == ["OIL T=400     K", "MU=.00874", "NU=1.06ᴇ⁻5", "K=.134", "CP=2337"], p1
    p2 = page(calc)
    assert p2[:5] == ["OIL 2/2", "PR=152", "RHO=825.1", "ALF=6.95ᴇ⁻8", "BET=7ᴇ⁻4"], p2


def test_negative_beta_display(calc):
    p1, v = lookup(calc, "WATER", 274)
    p2 = page(calc)
    assert v["B"] < 0 and p2[4].startswith("BET=⁻"), (p2, v)


def test_quit_deletes_scratch_list(calc):
    lookup(calc, "AIR", 300)
    page(calc)
    page(calc)
    calc.press("K7")
    calc.run(1.0)
    assert calc.error() is None, calc.text()
    try:
        calc.recv_var(T_LIST, b"\x5dPRP")
        assert False, "LPRP still exists after QUIT"
    except AssertionError:
        raise
    except Exception:
        pass


def test_chunk_boundaries(calc):
    """Rows where one stored chunk ends and the next begins (CHUNK = 7 intervals):
    air 450/800/1300/2000 K, water 305/340/373.15/420 K, oil 340/410 K."""
    sweep(calc, "AIR", [449.99, 450, 450.01, 800, 800.5, 1300, 1300.1, 1999.9, 2000, 2000.2])
    sweep(calc, "WATER", [305, 305.01, 340, 340.5, 373.15, 373.16, 419.9, 420, 420.1])
    sweep(calc, "OIL", [339.9, 340, 340.01, 410, 410.5])


def test_low_ram(calc):
    """Works with only ~4.2 KB of RAM left free (other variables fill the rest)."""
    from ti84emu import tifloat_encode
    n = 1200                                   # a 10.8 KB list -> RAM FREE 4222 with PROPS loaded
    calc.send_var(T_LIST, b"\x5dFILL", n.to_bytes(2, "little") + tifloat_encode(0) * n)
    for fluid, t in (("WATER", 425), ("AIR", 2999), ("OIL", 431 - 1)):
        _, v = lookup(calc, fluid, t)
        finish(calc)
        assert abs(v["P"] - ref(fluid, t)["P"]) < 1e-9 * abs(v["P"]), (fluid, v)
