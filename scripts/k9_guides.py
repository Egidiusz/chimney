"""K9'' screening of the guides C-C (one guide per level takes the full lateral load; play 0-10 mm).

Not calibrated: hand screening only. Lug 21 plastic out-of-plane bending, shell-lug fillet welds
(EN 1993-1-8 4.5.3.3, simplified method), M12 8.8 bolt shear (EN 1993-1-8 table 3.4). The local shell
stress at the lug root is not covered.
"""
import json, math
d=json.load(open('runs/C1-R4.json'))
gQ=1.4; fy=235; fu=360; gM0=1.0; gM2=1.25; bw=0.8
t=15.0; Lroot=255.0; arm=145+7.5   # lug thickness, root length along axis, lever to head mid
a=0.7*8.0
As=84.3; fub=800
for r in d['reactions'][1:]:
    F=gQ*r['H_wind_k']
    M=F*arm
    lug=M/(Lroot*t**2/4*fy/gM0)
    # weld: couple over two fillets, lever t + a, plus shear; simplified method 4.5.3.3 EN 1993-1-8
    fw=math.hypot(M/(t+a)/Lroot, F/(2*Lroot))
    Fw=fu/math.sqrt(3)/(bw*gM2)*a
    # bolts: 4 x M12 8.8 in shear (table 3.4)
    Fv=0.6*fub*As/gM2
    print(f"{r['support']}: F_Ed={F/1e3:.1f} kN  lug bending {lug:.2f}  weld {fw/Fw:.2f}  bolt shear {F/4/Fv:.2f}")
