from anytree.exporter import UniqueDotExporter

from querytre import zonesetq
from querytre import dgzonesetq
from querytre.dgzonesetq import WitnessType

from ppl import Constraint_System

zq = zonesetq.from_periods([("2/3","3/4")])
print(zq)
print("-----------------------------------------------")
zsq1 = zonesetq.from_periods([("15/100", "2/10")])
zsq2 = zonesetq.from_periods([("16/100", "3/10")])
zsq3 = zonesetq.from_periods([("16/100", "3/10"), ("21/100", "4/10"), ("34/100", "5/10")])
print(zsq1)
print(zsq2)
print(zsq3)
print("-----------------------------------------------")

dgs1 = dgzonesetq(zsq1, "p")
dgs2 = dgzonesetq(zsq2, "q")
dgs3 = dgzonesetq(zsq3, "r")

zst1 = dgs1 + dgs2
print(zst1)

zst2 = dgs1 & dgs2
print(zst2)

zst3 = dgs1 | dgs2
print(zst3)

zst4 = dgs3.kleene_plus()
print(zst4)

zst5 = dgs3.duration_restriction("11/100", "40/100")
print(zst5)


# [TODO]? add an additional check if the zone at index actually contains the interval
print("Test intersection:")
print(zst2.infer(0, ("16/100", "17/100"), witness_level=WitnessType.POLYTOPE))
print("Test union:")
print(zst3.infer(0, ("16/100", "17/100"), witness_level=WitnessType.POLYTOPE))
print("Test duration restriction:")
print(zst5.infer(0, ("16/100", "17/100"), witness_level=WitnessType.POLYTOPE))
print("Test atomic:")
print(dgs3.infer(0, ("16/100", "17/100"), witness_level=WitnessType.POLYTOPE))
print("Test concatenation:")
concat_infer_test = zst1.infer(0, ("16/100", "17/100"), witness_level=WitnessType.POLYTOPE)
print(concat_infer_test)
print("Test Kleene plus:")
kindex = 4
kplus_infer_test = zst4.infer(kindex, ("18/100", "4/10"), witness_level=WitnessType.POLYTOPE)
print(kplus_infer_test)


print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
dt = zst4.create_tree(kindex, ("18/100", "4/10"), witness_level=WitnessType.POLYTOPE)
dt.print()
print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")

zsq10 = zonesetq.from_periods([("16/100", "3/10")])
zsq11 = zonesetq.from_periods([("21/100", "4/10")])
zsq12 = zonesetq.from_periods([("34/100", "5/10")])

dgs10 = dgzonesetq(zsq10, "l")
dgs11 = dgzonesetq(zsq11, "m")
dgs12 = dgzonesetq(zsq12, "n")

dgstemp1 = dgs10 | dgs11

dgstemp2 = dgstemp1 | dgs12

zst6 = dgstemp2.kleene_plus()
print(zst6)

print("===============================================")
dt = zst6.create_tree(kindex, ("18/100", "4/10"), witness_level=WitnessType.POLYTOPE)
dt.print()

awzc = dt.get_all_witness_zone_constraints()

print("*******************************")
print(awzc)
print("*******************************")

awz = dt.get_all_witness_zone()

print("*******************************")
print(awz)
print("*******************************")

diag_root_node = dt.anytree_node()
UniqueDotExporter(diag_root_node).to_picture("poly_diag.png")
print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")

