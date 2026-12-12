# UNITCONV: CHBE 344 unit converter

Any-to-any conversion within a category, built from the unit table in the CHBE 344
study guide appendix ("Units, conversions and constants"). Edit the table in
`gen_unitconv.py`, then run `venv/bin/python programs/chbe344/unitconv/gen_unitconv.py` to rewrite
`UNITCONV.bas`. Don't hand-edit the .bas.

## Use
1. `prgmUNITCONV`, pick a category (3 menu pages, `MORE` moves on).
2. The units are listed with numbers. Answer `FROM?` and `TO?` with unit numbers
   (an unknown number asks again), then `VALUE?` (any expression, e.g. `2*3` or `(-)40`).
3. The screen shows value, from-unit, `=`, result, to-unit.

| Page | Categories |
|---|---|
| 1 | viscosity, length, area, volume, volumetric flow, mass |
| 2 | mass flow, moles, density, pressure, energy, power |
| 3 | heat-transfer coefficient U, specific heat cp, enthalpy (Btu/lb), temperature, temperature difference, constants (g, gc, air M, R) |

Short names: `UM` µm · `PSF` lbf/ft² · `DYN` dyn/cm² · `INHG`/`MMHG` inches/mm of mercury (mmHg = torr)
· `KG/MN` kg/min · `CFM` ft³/min · `GPM` US gal/min · `F`, `R` °F, °R · `TEMP DIFF` converts a
ΔT (ΔT_F = 1.8 ΔT_C), `TEMPERATURE` converts a reading (°F = 1.8 °C + 32).

Factors come from exact definitions (ft = 0.3048 m, lb = 0.45359237 kg, gal = 231 in³,
Btu_IT = 1055.05585 J, lbf = 4.44822 N), written with 10 significant figures.
Pressures are absolute: psia = psig + 14.7.

## Variables it uses
Only its own: lists `ʟUC` (factors) and `ʟUCV` (category, count, width, from, to, value,
result; the last result is `ʟUCV(7)`), and strings `Str9` (unit table) and `Str0` (input).

## Tests
`./ti84 test programs/chbe344/unitconv`: 12 tests, including 45 conversions checked against the
values printed on the sheet. Screens are kept to 5 lines or fewer: a full screen
(6 Disp lines, `Done` and the cursor) showed the LCD shifted by 2 px in the emulator,
with the top line cut off.
