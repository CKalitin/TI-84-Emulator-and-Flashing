# PROPS: MECH 375 property-table interpolator (TI-84 Plus)

Linear interpolation in the MECH 375 final-exam handout's property tables, shown in SI:

| Menu | Table (handout) | Range |
|---|---|---|
| AIR | Air at 1 atm (p. 9) | 100 to 3000 K |
| WATER | Saturated water, liquid columns first, then vapour (p. 10) | 273.15 to 430 K |
| OIL | Unused engine oil (p. 10) | 273 to 430 K |

## How to use

1. `PRGM` → `PROPS` → `ENTER`.
2. Pick fluid and unit in one key: `1` air K, `2` air °C, `3` water K, `4` water °C, `5` oil K, `6` oil °C, `7` quit.
3. Type T and press `ENTER` (°C is converted with +273.15). Out-of-range T says OUT OF RANGE and gives the table range. It does not extrapolate.
4. Each page shows 4 properties to 5 significant figures. `ENTER` goes to the next page, then back to the menu.
5. Results stay in variables for follow-up work, e.g. `ReD = 4ṁ/(πDM)` or `h = Nu*K/D`.

## Screens and units (SI)

| Fluid | Page 1 | Page 2 | Page 3 | Page 4 |
|---|---|---|---|---|
| AIR | MU (Pa·s), NU (m²/s), K (W/m·K), CP (J/kg·K) | PR, RHO (kg/m³), ALF (m²/s), B1/T = 1/T (1/K, ideal gas) | | |
| WATER | MU_f, NU_f, K_f, CP_f | PR_f, RHO_f, ALF_f, BET_f (1/K) | HFG (J/kg), PSAT (Pa), SIG (N/m), VG (m³/kg) | MUG, KG, CPG, PRG (vapour) |
| OIL | MU, NU, K, CP | PR, RHO, ALF, BET (1/K) | | |

Water: the handout gives v_f, not ρ or ν. PROPS shows RHO = 1/v_f, NU = μ_f·v_f and
ALF = k_f/(ρ_f c_p,f), each from the interpolated table columns. β_f is blank at 430 K
in the handout, so above 420 K BET shows `N/A >420K` and B is set to 0.

## Variables it writes

| Var | Holds (SI) |
|---|---|
| T | temperature used, K |
| M | μ, dynamic viscosity |
| N | ν, kinematic viscosity |
| K | k, conductivity |
| C | c_p |
| P | Pr |
| R | ρ |
| A | α |
| B | β (air: 1/T; water above 420 K: 0) |
| θ | scratch (row index, °C flag) |
| ʟPRP | scratch list (the current table chunk), deleted on QUIT |

It doesn't touch Str0–Str9, L₁–L₆, matrices or any other letter. UNITCONV's ʟUCV and ʟUC are unaffected.

## Memory

- `PROPS.8xp` is 9,973 bytes. In RAM it takes about 9.9 KB of the 24 KB free on a cleared TI-84 Plus.
- All table data is inside the program, so it needs no other variables. Each lookup builds only the chunk of up to 8 rows that brackets T.
- Needs about 1.2 KB of free RAM to run. Tested in the emulator with only 1.2 KB left.
- Archive it between uses if RAM is tight: `2nd MEM` → `2` → `7:Prgm` → select → `ENTER`. Unarchive it before running, because the TI-84 Plus OS can't run an archived program.

## Data and checks

- `air.txt`, `water.txt` and `oil.txt` were transcribed from 300 dpi renders of the handout.
- Every row was read twice from different crops: row blocks first, then column strips. The two reads matched with 0 differences.
- Column trends and cross-consistency were checked: ν = μ/ρ, Pr = μc_p/k, α = k/(ρc_p), all within 1.2 % except water Pr_f at 373.15 K (1.7 %, as printed in the handout).
- The trend reversals in the handout are real: air c_p has its minimum at 250 K, air Pr dips at 550 and 1500 K, and oil k is 144 at 280 K.

`gen_props.py` generates `PROPS.bas` from these files. Never hand-edit the `.bas`; edit the
data or the generator and rerun it.

## Tests

`./ti84 test programs/mech375/props` (inside the TI-84 pipeline repo) runs 20 emulator tests:
- hand-computed golden values (oil, water, air);
- sweeps of every stored variable against plain-Python interpolation, including chunk boundaries and both table ends;
- exact table rows;
- °C input;
- out-of-range inputs;
- every screen's layout;
- QUIT clean-up;
- running with only ~1.2 KB of RAM free.
