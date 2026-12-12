# Flash PROPS (MECH 375) and delete the MECH 360 programs

Run this on the laptop the TI-84 Plus is plugged into, from the repo root.

## 1. Pull

```bash
git pull origin main
```

PROPS is at `programs/mech375/props/PROPS.bas`.

## 2. Check the link

```bash
./ti84 hw ping
```

If it fails, unplug and replug the cable, or press ON, then try again.

## 3. Test PROPS in the emulator (must pass before flashing)

```bash
./ti84 test programs/mech375/props
```

All tests must say PASS. If any fail, stop and fix them first.

## 4. Flash PROPS

```bash
./ti84 flash programs/mech375/props/PROPS.bas
```

Optional byte check (should match the built `.8xp`):

```bash
./ti84 hw get program PROPS
```

## 5. Check that it works on the real LCD

Air at 300 K. The fluid menu picks on a single keypress with no ENTER, so don't
use `hw run -i` for the menu choice (its ENTER would land on the T prompt):

```bash
./ti84 hw run PROPS --wait 2
```

```bash
./ti84 hw keys "1"
```

```bash
./ti84 hw keys "300\n"
```

```bash
./ti84 hw screen out/HW_PROPS.png
```

Expect page 1 for air at 300 K: MU, NU, K, CP. The handout gives k = 26.3e-3 W/m·K and
c_p = 1007 J/kg·K at 300 K.
Run `./ti84 hw keys "\n"` to page through, then `7` to quit.
Only this step proves it works. A successful transfer is not enough.

Note: PROPS overwrites the real variables A, B, C, K, M, N, P, R, T, θ and the list
ʟPRP (see `programs/mech375/props/README.md`). Anything you had stored in those gets lost.

## 6. Delete the MECH 360 programs (on the calculator)

The harness has no delete command, so do this by hand:

1. `2nd` `MEM` (the `+` key) → `2:Mem Mgmt/Del...` → `7:Prgm...`
2. Move the cursor to a program and press `DEL`. If it asks, choose `2:Yes`.
3. Repeat for each program in the list below that is on your calculator:

| Program | Source |
|---|---|
| AREAMOM | `programs/mech360/areamom` |
| BENDING | `programs/mech360/bending` |
| INVAR | `programs/mech360/invar` |
| STRESS | `programs/mech360/stress` |
| TRACE | `programs/mech360/trace` |
| PLAST | branch `mech360-programs` |
| PLAST1 | branch `mech360-programs` |
| SCENT | branch `mech360-programs` |
| EULER | branch `mech360-programs` |
| SECT | branch `mech360-programs` |
| SHEAR | branch `mech360-programs` |
| SECANT | branch `mech360-programs` |
| AISC | branch `mech360-programs` |
| MOHR | branch `mech360-programs` |

Leave **PROPS** (MECH 375) and **UNITCONV** (CHBE 344) on the calculator.
Archived programs show a `*` in that list. `DEL` removes them too.

To get any of them back later: `./ti84 flash programs/mech360/<name>/<NAME>.bas`, or
check out the `mech360-programs` branch for the other nine.

## 7. Final check

`2nd` `MEM` → `2` → `7`: only the programs you want to keep should be listed.
`PRGM` → `PROPS` → `ENTER` should open the fluid menu.
