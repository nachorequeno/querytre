from anytree.exporter import UniqueDotExporter

from querytre import zonesetq
from querytre import dgzonesetq
from querytre.dgzonesetq import WitnessType
import timedrel.timedrel_ext_rational as ext

from ppl import NNC_Polyhedron, Variable
from copy import copy

"""
Disable filtering
"""
dgzonesetq.set_filtering(False)
print("Filtering enabled:", dgzonesetq.is_filtering_enabled())


def substitute_witnesses(dt, witnesses):
    node = copy(dt)
    node.children = []
    node_vars = node.witness.zone_constraints_list[-1].vars
    node.witness = tuple(float(witnesses[node_var.id()]) for node_var in node_vars)
    for child in dt.children:
        node.children.append(substitute_witnesses(child, witnesses))

    return node

def optimize_over_polytope(ph, objective, max=False, dt=None):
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

        if dt is not None:
            sub_dt = substitute_witnesses(dt, coords)
            sub_diag_root_node = sub_dt.anytree_node()
            UniqueDotExporter(sub_diag_root_node).to_picture("poly_kleene_sub.png")


    else:
        print("Infeasible or unbounded.")






zp = zonesetq.from_periods([("0", "10")])
dp = dgzonesetq(zp, "p")
print("----------------------------------")
print(dp)

zq = zonesetq.from_periods([("0", "10")])
dq = dgzonesetq(zq, "q")
print("----------------------------------")
print(dq)

dporq = dp | dq
print("----------------------------------")
print(dporq)

phi = dporq.kleene_plus(min_iter=3)
print("----------------------------------")
print(phi)
print("----------------------------------")

dt = phi.create_tree(19, ("0", "10"), witness_level=WitnessType.POLYTOPE)

dt.print()

diag_root_node = dt.anytree_node()
UniqueDotExporter(diag_root_node).to_picture("poly_kleene_test.png")

awzc = dt.get_all_witness_zone_constraints()

print("*******************************")
print(awzc)
print("*******************************")

awz = dt.get_all_witness_zone()

print("*******************************")
print(awz)
print("*******************************")

p_expr = dp.get_notation()
q_expr = dq.get_notation()
print("*******************************")
print("p duration lin expr")
duration_p = sum(zc.vars[1] - zc.vars[0] for zc in awzc if zc.expr == p_expr)
print(duration_p)
print("q duration lin expr")
duration_q = sum(zc.vars[1] - zc.vars[0] for zc in awzc if zc.expr == q_expr)
print(duration_q)

num_vars = awz.space_dimension()
duration_abs_diff = Variable(num_vars)

duration_diff = duration_p - duration_q

# Add abs diff constraints
awz.insert(duration_abs_diff >= duration_diff)
awz.insert(duration_abs_diff >= -duration_diff)

objective = duration_abs_diff*1

print("*******************************")
polytope = NNC_Polyhedron(awz)

print(polytope.minimized_constraints())




optimize_over_polytope(polytope, objective, dt=dt)


