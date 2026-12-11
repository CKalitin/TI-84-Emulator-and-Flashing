ClrHome
Lbl M1
Menu("UNITS 1/3","VISCOSITY",V,"LENGTH",L,"AREA",A,"VOLUME",VO,"VOL FLOW",Q,"MASS",MA,"MORE",M2)
Lbl M2
Menu("UNITS 2/3","MASS FLOW",MF,"MOLES",MO,"DENSITY",D,"PRESSURE",P,"ENERGY",E,"POWER",PW,"MORE",M3)
Lbl M3
Menu("UNITS 3/3","HEAT TRANS U",U,"SPEC HEAT CP",CP,"ENTHALPY H",H,"TEMPERATURE",T,"TEMP DIFF",DT,"CONSTANTS",K,"QUIT",X)
Lbl V
"1 PA*S          2 P (POISE)     3 CP            4 LB/(FT*S)     5 LB/(FT*H)     6 LBF*S/FT2     "→Str9
{1,6,16,0,0,0,0}→ʟUCV
{1,.1,.001,1.488163944,.0004133788732,47.88025898}→ʟUC
Goto Z
Lbl L
"1 M     2 CM    3 MM    4 UM    5 KM    6 FT    7 IN            "→Str9
{2,7,8,0,0,0,0}→ʟUCV
{1,.01,.001,1ᴇ⁻6,1000,.3048,.0254}→ʟUC
Goto Z
Lbl A
"1 M2    2 CM2   3 MM2   4 FT2   5 IN2           "→Str9
{3,5,8,0,0,0,0}→ʟUCV
{1,.0001,1ᴇ⁻6,.09290304,.00064516}→ʟUC
Goto Z
Lbl VO
"1 M3    2 L     3 CM3   4 GAL   5 FT3   6 IN3   "→Str9
{4,6,8,0,0,0,0}→ʟUCV
{1,.001,1ᴇ⁻6,.003785411784,.02831684659,1.6387064ᴇ⁻5}→ʟUC
Goto Z
Lbl Q
"1 M3/S  2 M3/H  3 L/S   4 L/MIN 5 GPM   6 FT3/S 7 CFM           "→Str9
{5,7,8,0,0,0,0}→ʟUCV
{1,.0002777777778,.001,1.666666667ᴇ⁻5,6.30901964ᴇ⁻5,.02831684659,.0004719474432}→ʟUC
Goto Z
Lbl MA
"1 KG    2 G     3 LB    4 TONNE "→Str9
{6,4,8,0,0,0,0}→ʟUCV
{1,.001,.45359237,1000}→ʟUC
Goto Z
Lbl MF
"1 KG/S  2 KG/H  3 LB/S  4 LB/H  5 G/S   6 KG/MN "→Str9
{7,6,8,0,0,0,0}→ʟUCV
{1,.0002777777778,.45359237,.0001259978806,.001,.01666666667}→ʟUC
Goto Z
Lbl MO
"1 MOL   2 KMOL  3 LBMOL         "→Str9
{8,3,8,0,0,0,0}→ʟUCV
{1,1000,453.59237}→ʟUC
Goto Z
Lbl D
"1 KG/M3         2 G/CM3         3 G/L           4 LB/FT3        5 LB/GAL        "→Str9
{9,5,16,0,0,0,0}→ʟUCV
{1,1000,1,16.01846337,119.8264273}→ʟUC
Goto Z
Lbl P
"1 PA    2 KPA   3 MPA   4 BAR   5 ATM   6 PSI   7 PSF   8 INHG  9 MMHG  10 DYN  "→Str9
{10,10,8,0,0,0,0}→ʟUCV
{1,1000,1000000,100000,101325,6894.757293,47.88025898,3386.389,133.3223684,.1}→ʟUC
Goto Z
Lbl E
"1 J     2 KJ    3 BTU   4 KWH   5 CAL   6 KCAL  "→Str9
{11,6,8,0,0,0,0}→ʟUCV
{1,1000,1055.055853,3600000,4.184,4184}→ʟUC
Goto Z
Lbl PW
"1 W     2 KW    3 HP    4 BTU/H 5 KJ/H  6 BTU/S "→Str9
{12,6,8,0,0,0,0}→ʟUCV
{1,1000,745.6998716,.2930710702,.2777777778,1055.055853}→ʟUC
Goto Z
Lbl U
"1 W/(M2*K)      2 KW/(M2*K)     3 BTU/(H*FT2*F) "→Str9
{13,3,16,0,0,0,0}→ʟUCV
{1,1000,5.678263341}→ʟUC
Goto Z
Lbl CP
"1 J/(KG*K)      2 KJ/(KG*K)     3 BTU/(LB*F)    4 CAL/(G*C)     "→Str9
{14,4,16,0,0,0,0}→ʟUCV
{1,1000,4186.8,4184}→ʟUC
Goto Z
Lbl H
"1 J/KG          2 KJ/KG         3 BTU/LB        "→Str9
{15,3,16,0,0,0,0}→ʟUCV
{1,1000,2326}→ʟUC
Goto Z
Lbl T
"1 C     2 F     3 K     4 R     "→Str9
{16,4,8,0,0,0,0}→ʟUCV
{1}→ʟUC
Goto Z
Lbl DT
"1 K     2 C     3 F     4 R     "→Str9
{17,4,8,0,0,0,0}→ʟUCV
{1,1,.5555555556,.5555555556}→ʟUC
Goto Z
Lbl Z
ClrHome
Disp sub(Str9,1,15)
If length(Str9)>16
Disp sub(Str9,17,15)
If length(Str9)>32
Disp sub(Str9,33,15)
If length(Str9)>48
Disp sub(Str9,49,15)
If length(Str9)>64
Disp sub(Str9,65,15)
If length(Str9)>80
Disp sub(Str9,81,15)
Repeat ʟUCV(4)≥1 and ʟUCV(4)≤ʟUCV(2) and not(fPart(ʟUCV(4))) and ʟUCV(5)≥1 and ʟUCV(5)≤ʟUCV(2) and not(fPart(ʟUCV(5)))
Input "FROM? ",Str0
If not(length(Str0))
"0"→Str0
expr(Str0)→ʟUCV(4)
Input "TO? ",Str0
If not(length(Str0))
"0"→Str0
expr(Str0)→ʟUCV(5)
End
Input "VALUE? ",Str0
If not(length(Str0))
"0"→Str0
expr(Str0)→ʟUCV(6)
If ʟUCV(1)=16
Then
ʟUCV(6)→ʟUCV(7)
If ʟUCV(4)=2
(ʟUCV(6)-32)/1.8→ʟUCV(7)
If ʟUCV(4)=3
ʟUCV(6)-273.15→ʟUCV(7)
If ʟUCV(4)=4
ʟUCV(6)/1.8-273.15→ʟUCV(7)
If ʟUCV(5)=2
1.8ʟUCV(7)+32→ʟUCV(7)
If ʟUCV(5)=3
ʟUCV(7)+273.15→ʟUCV(7)
If ʟUCV(5)=4
1.8(ʟUCV(7)+273.15)→ʟUCV(7)
Else
ʟUCV(6)ʟUC(ʟUCV(4))/ʟUC(ʟUCV(5))→ʟUCV(7)
End
ClrHome
Disp ʟUCV(6),sub(Str9,ʟUCV(3)(ʟUCV(4)-1)+3+(ʟUCV(4)≥10),ʟUCV(3)-3-(ʟUCV(4)≥10))
Disp "="
Disp ʟUCV(7),sub(Str9,ʟUCV(3)(ʟUCV(5)-1)+3+(ʟUCV(5)≥10),ʟUCV(3)-3-(ʟUCV(5)≥10))
Stop
Lbl K
Menu("CONSTANTS","G, GC, AIR M",KG,"R, SI UNITS",KR,"R, US UNITS",KU,"BACK",M3)
Lbl KG
ClrHome
Disp "G=9.80665 M/S2"," =32.174 FT/S2","GC=32.174","LBM*FT/(LBF*S2)","AIR=28.97 G/MOL"
Stop
Lbl KR
ClrHome
Disp "R=8.31446","  J/(MOL*K)","R=.082057","  L*ATM/(MOL*K)"
Stop
Lbl KU
ClrHome
Disp "R=10.7316","  PSI*FT3","  /(LBMOL*R)","R=1.98588","  BTU/(LBMOL*R)"
Stop
Lbl X
ClrHome
