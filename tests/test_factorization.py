from anytree.exporter import UniqueDotExporter

from querytre import zonesetq
from querytre import dgzonesetq

true = zonesetq.from_periods([("0","5")])
print(true)
print("-----------------------------------------------")
dtrue = dgzonesetq(true, "true")
print("-----------------------------------------------")
print(dtrue)
print("-----------------------------------------------")

p = zonesetq.from_periods([("0", "4")])
np = zonesetq.from_periods([("4", "5")])
q = zonesetq.from_periods([("1", "5")])
nq = zonesetq.from_periods([("0","1")])

print("-----------------------------------------------")
print(p)
print(np)
print(q)
print(nq)
print("-----------------------------------------------")

dp = dgzonesetq(p, "p")
dnp = dgzonesetq(np, "np")
dq = dgzonesetq(q, "q")
dnq = dgzonesetq(nq, "nq")

print("-----------------------------------------------")
print(dp)
print(dnp)
print(dq)
print(dnq)
print("-----------------------------------------------")

psi1 = dp.duration_restriction("4","5") + dnp
print("-----------------------------------------------")
print(psi1)
print("-----------------------------------------------")

psi2 = dnq + dq.duration_restriction("4","5")
print("-----------------------------------------------")
print(psi2)
print("-----------------------------------------------")

psi3 = dtrue + (dp & dq) + dtrue
print("-----------------------------------------------")
print(psi3)
print("-----------------------------------------------")

psi = psi1 & psi2 & psi3
print("-----------------------------------------------")
print(psi)
print("-----------------------------------------------")

dt = psi.create_tree(0,("0", "5"))

print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
print(dt.factorization())
print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
print(dt.implicant())
print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")

# Visualize and store as image
diag_root_node = dt.anytree_node()
UniqueDotExporter(diag_root_node).to_picture("factor.png")

exit(0)

print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
dt = dgs1.create_tree(0,("16/100", "17/100"))
dt.print()
print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")

zst1 = dgs1 + dgs2
print(zst1)

print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
dt = zst1.create_tree(0,("16/100", "17/100"))
dt.print()
print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")

zst2 = dgs1 & dgs2
print(zst2)

print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
dt = zst2.create_tree(0,("16/100", "17/100"))
dt.print()
print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")

zst3 = dgs1 | dgs2
print(zst3)

print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
dt = zst3.create_tree(0,("16/100", "17/100"))
dt.print()
print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")

zst4 = dgs3.kleene_plus()
print(zst4)

print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
dt = zst4.create_tree(0,("16/100", "17/100"))
dt.print()
print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")

zst5 = dgs3.duration_restriction("11/100", "13/100")
print(zst5)

print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
dt = zst6.create_tree(kindex, ("18/100", "4/10"))
dt.print()
print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
print(dt.factorization())
print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
print(dt.implicant())
print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")

# Visualize and store as image
diag_root_node = dt.anytree_node()
UniqueDotExporter(diag_root_node).to_picture("diag.png")
