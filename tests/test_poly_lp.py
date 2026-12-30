from anytree.exporter import UniqueDotExporter

from querytre import zonesetq
from querytre import dgzonesetq
from querytre.dgzonesetq import WitnessType
import timedrel.timedrel_ext_rational as ext

from ppl import NNC_Polyhedron, Variable

def optimize_over_polytope(ph, objective, max=False):
    if max:
        result = ph.maximize(objective)
    else:
        result = ph.minimize(objective)

    if result['bounded']:
        if max:
            val = result['sup_n'] / result['sup_d']
        else:
            val = result['inf_n'] / result['inf_d']
        pt = result['generator']
        div = pt.divisor()
        coords = [c / div for c in pt.coefficients()]
        if max:
            print(f"Optimal value: {val} (attained: {result['maximum']})")
        else:
            print(f"Optimal value: {val} (attained: {result['minimum']})")
        print(f"Witness point: {coords}")
    else:
        print("Infeasible or unbounded.")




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

dt = phi.create_tree(0, ("0", "10"), witness_level=WitnessType.POLYTOPE)

dt.print()

diag_root_node = dt.anytree_node()
UniqueDotExporter(diag_root_node).to_picture("poly_test.png")

awzc = dt.get_all_witness_zone_constraints()

print("*******************************")
print(awzc)
print("*******************************")

awz = dt.get_all_witness_zone()

print("*******************************")
print(awz)
print("*******************************")

polytope = NNC_Polyhedron(awz)

print(polytope.minimized_constraints())


objective = Variable(2) - Variable(0)

optimize_over_polytope(polytope, objective)

optimize_over_polytope(polytope, objective, max=True)

