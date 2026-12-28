from anytree.exporter import UniqueDotExporter

from querytre import zonesetq
from querytre import dgzonesetq
from querytre.dgzonesetq import WitnessType
import timedrel.timedrel_ext_rational as ext

zp = zonesetq.from_periods([("0", "8")])
dgp = dgzonesetq(zp, "p")
print("----------------------------------")
print(dgp)
true = zonesetq.from_periods([("0", "10")])
dgt = dgzonesetq(true, "true")
print("----------------------------------")
print(dgt)
dgpdr = dgp.duration_restriction("5", "10")
print("----------------------------------")
print(dgpdr)
phi = dgpdr + dgt
print("----------------------------------")
print(phi)
print("----------------------------------")

dt = phi.create_tree(0, ("0", "10"), witness_level=WitnessType.ZONE)
dt.print()
diag_root_node = dt.anytree_node()

UniqueDotExporter(diag_root_node).to_picture("zone_test.png")

zone_witnesses_p = dt.get_witnesses(dgp.get_notation())
print(zone_witnesses_p)

witness_set = ext.zone_set()

zone_witness_set = ext.zone_set()

for zone in zone_witnesses_p:
	zone_witness_set.add(zone)
	witness_set.add(zone)

point_witness_set = ext.zone_set()

for i in range(0, 10):
	dt = phi.create_tree(0, ("0", "10"), random=True)
	witnesses_p = dt.get_witnesses(dgp.get_notation())
	for witness in witnesses_p:
		point_witness_set.add_from_period_both_anchor_string(*witness)
		witness_set.add_from_period_both_anchor_string(*witness)

source_set = ext.zone_set()

for zone in zp:
	source_set.add(zone)

witness_zsq = zonesetq(witness_set)
print(witness_zsq)

list_zoneset = [zone_witness_set, point_witness_set, source_set]
colors = ["blue", "red", "black"]

zimage = witness_zsq.get_image_alpha(list_zoneset=list_zoneset, colors=colors)
zimage.save('wzone.png')

