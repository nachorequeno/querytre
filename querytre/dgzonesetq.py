import timedrel.timedrel_ext_diag as ext
import timedrel.timedrel_ext_rational as extrat
import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure
import io
from PIL import Image
from anytree import Node, RenderTree
from fractions import Fraction
from ppl import Variable, Constraint_System, C_Polyhedron

from enum import Enum
from dataclasses import dataclass, field

@dataclass
class ZoneConstraints:
    vars: list[Any] = field(default_factory=list)
    zone: Any = None
    expr: str = ""

@dataclass
class PolytopeWitness:
  num_vars: int
  zone_constraints_list: list[ZoneConstraints] = field(default_factory=list)

  def __str__(self) -> str:
    szcl = [str(zc) for zc in self.zone_constraints_list]
    szcl = "\n  ".join(szcl) if szcl else "None"
    return f" num_vars:{self.num_vars} \n  {szcl}"


class WitnessType(Enum):
    POINT = 1
    ZONE = 2
    POLYTOPE = 3

class TargetType(Enum):
    POINT = 1
    ZONE = 2
    POLYTOPE = 3


def merge_intervals(intervals):
    if not intervals:
        return []

    merged = [intervals[0]]

    for start, end in intervals[1:]:
        last_begin, last_end = merged[-1]

        if start == last_end:
            merged[-1] = (last_begin, end)
        else:
            merged.append((start, end))

    return merged


def factorization_conjunction(fc1: list(tuple[tuple[str,str], set[str]]),
        fc2: list(tuple[tuple[str,str], set[str]])) -> list(tuple[tuple[str,str], set[str]]):
    len1 = len(fc1)
    len2 = len(fc2)
    i = 0
    j = 0
    factorization = []
    assert len(fc1) > 0 and len(fc2) > 0, "Matches have non-empty witness factorizations"
    assert fc1[0][0][0] == fc2[0][0][0], "Factorizations should start at the same time point for conjunction"
    t = fc1[0][0][0]
    while i < len1 and j < len2:
        period1, predicates1 = fc1[i]
        period2, predicates2 = fc2[j]
        pend1 = period1[1]
        pend2 = period2[1]
        fpend1 = Fraction(period1[1])
        fpend2 = Fraction(period2[1])
        predicates = predicates1 | predicates2
        if fpend1 < fpend2:
            period = (t, pend1)
            factorization.append((period, predicates))
            t = pend1
            i += 1
        elif fpend2 < fpend1:
            period = (t, pend2)
            factorization.append((period, predicates))
            t = pend2
            j += 1
        else:
            period = (t, pend2)
            factorization.append((period, predicates))
            t = pend2
            j += 1
            i += 1

    return factorization

class diagtree(object):
    """Diagnostics tree for TRE"""
    def __init__(self, op_type, witness, notation="", children=None, witness_level=WitnessType.POINT):
        if children is None:
            children = []
        self.op_type = op_type
        self.witness = witness
        self.notation      = notation
        self.children      = children
        self.witness_level = witness_level
    def print(self, decimal=False, places=3):
        if decimal and self.witness_level == WitnessType.POINT:
            print(self.notation, [round(float(Fraction(point)), places) for point in self.witness])
        else:
            print(self.notation, self.witness)
        for child in self.children:
            child.print(decimal=decimal)
    def anytree_node(self, parent=None, decimal=False, places=3):
        notation = self.notation
        if self.witness_level == WitnessType.POINT:
            begin = self.witness[0]
            end   = self.witness[1]
            if decimal:
                begin = round(float(Fraction(self.witness[0])), places)
                end   = round(float(Fraction(self.witness[1])), places)
            whole_node_label = notation + " <--> [" + str(begin) + "," + str(end) + "]"
        elif self.witness_level == WitnessType.ZONE:
            whole_node_label = notation + "<--> " + str(self.witness)
        elif self.witness_level == WitnessType.POLYTOPE:
            whole_node_label = notation + "<--> " + str(self.witness)

        if parent is None:
            whole_node = Node(whole_node_label)
        else:
            whole_node = Node(whole_node_label, parent=parent)
        for child in self.children:
            child_tree_node = child.anytree_node(parent=whole_node, decimal=decimal, places=places)

        return whole_node

    # Get factorization from the tree
    def factorization(self, decimal=False, places=3) -> list(tuple[tuple[str,str], list[str]]):
        if self.op_type == "atomic":
            # Atomic predicate or proposition
            assert len(self.children) == 0, "Atomic predicates or propostions do not have children"
            witness = self.witness
            if decimal:
                witness = tuple(round(float(Fraction(point)), places) for point in witness)
            return [(witness, set([self.notation]))]
        elif self.op_type == "concat":
            # Concatenation
            assert len(self.children) == 2, "Concatenation has two operands"
            factorization = []
            for child in self.children:
                ch_factorization = child.factorization(decimal=decimal)
                factorization.extend(ch_factorization)
            return factorization
        elif self.op_type == "kplus":
            # Kleene plus
            factorization = []
            for child in self.children:
                ch_factorization = child.factorization(decimal=decimal)
                factorization.extend(ch_factorization)
            return factorization
        elif self.op_type == "durarest":
            # Duration restriction
            assert len(self.children) == 1, "Duration restriction has one operand"
            return self.children[0].factorization(decimal=decimal)
        elif self.op_type == "or":
            # Or
            assert len(self.children) == 1, "We explore only one path in Or"
            return self.children[0].factorization(decimal=decimal)
        elif self.op_type == "and":
            # And
            assert len(self.children) == 2, "Intersection has two operands"
            ch1_factorization = self.children[0].factorization(decimal=decimal)
            ch2_factorization = self.children[1].factorization(decimal=decimal)

            return factorization_conjunction(ch1_factorization, ch2_factorization)


    # Get the sufficient signal factors from factorization
    def implicant(self, decimal=False, places=3)-> dict[str, tuple[str,str]]:
        factorization = self.factorization(decimal=decimal, places=places)
        implicant = {}

        for period, predicates in factorization:
            for predicate in predicates:
                if predicate not in implicant:
                    implicant[predicate] = [period]
                else:
                    implicant[predicate].append(period)

        for phi in implicant:
            implicant[phi] = merge_intervals(implicant[phi])

        return implicant

    def get_witnesses(self, subexpression: str):
        """
        subexpression: str
        Get witnesses for a subexpression given in string notation
        Use get_notation() to get the notation for an expression
        """
        witnesses = []
        if(self.notation == subexpression):
            witnesses.append(self.witness)

        for child in self.children:
            child_witnesses = child.get_witnesses(subexpression)
            witnesses.extend(child_witnesses)

        return witnesses

    def get_all_witness_zone_constraints(self):
        all_witness_zone_constraints = []
        if self.witness_level == WitnessType.POLYTOPE:
            all_witness_zone_constraints.append(self.witness.zone_constraints_list[-1])

            for child in self.children:
                child_all_witness_zone_constraints = child.get_all_witness_zone_constraints()
                all_witness_zone_constraints.extend(child_all_witness_zone_constraints)

            return all_witness_zone_constraints
        else:
            return []


    def get_all_witness_zone(self):
        # Helper function to add constraints from a zone
        def add_constraints_from_zone(cs, variables, zone):
            t, tp = variables

            bmin = zone.bmin()
            bmax = zone.bmax()
            emin = zone.emin()
            emax = zone.emax()
            dmin = zone.dmin()
            dmax = zone.dmax()

            bounds = [bmin, bmax, emin, emax, dmin, dmax]
            lin_exprs = [t, t, tp, tp, tp-t, tp-t]
            is_maxs = [False, True, False, True, False, True]

            for bound, lin_expr, is_max in zip(bounds, lin_exprs, is_maxs):
                num = bound.value.numerator
                den = bound.value.denominator
                if is_max:
                    if bound.sign:
                        cs.insert(lin_expr*den<=num)
                    else:
                        cs.insert(lin_expr*den<num)
                else:
                    if bound.sign:
                        cs.insert(lin_expr*den>=num)
                    else:
                        cs.insert(lin_expr*den>num)


        cs = Constraint_System()

        awzc = self.get_all_witness_zone_constraints()

        for constraint in awzc:
            add_constraints_from_zone(cs, constraint.vars, constraint.zone)

        return cs




class dgzonesetq(object):
    """Python wrapper for dgzone_set C++ class"""

    # To enable and disable filtering
    _filtering_enabled: bool = True

    @classmethod
    def set_filtering(cls, enabled: bool) -> None:
        if not isinstance(enabled, bool):
            raise TypeError("enabled must be a boolean")
        cls._filtering_enabled = enabled

    @classmethod
    def is_filtering_enabled(cls) -> bool:
        return cls._filtering_enabled


    def __init__(self, zsq, notation="", children=None, op_type="atomic", timing_parameters=None):
        """Initialize the dgzone_set object.

        Args:
            data: Rational zone set from which the dgzone_set will be created.
            notation (str, optional): The notation associated with the dgzone_set.
            children (list, optional): The list of children in the parse tree.
            op_type (str): The type of operator denoted with a string
            timing_parameters [list, optional]: The timing parameters
        """
        if children is None:
            children = []

        # Assuming data is a rational zone_set and a string notation for dgzone_set
        if isinstance(zsq, ext.dgzone_set):
            self.container = zsq
            self.notation = zsq.get_notation()
        else:
            self.container = ext.dgzone_set(zsq.container, notation)
            self.notation = notation

        self.children = children
        self.op_type = op_type
        if timing_parameters is None:
            self.timing_parameters = []
        else:
            self.timing_parameters = timing_parameters

    def __and__(self, other):
        """Intersection operator (&) for dgzone_set."""
        return dgzonesetq(self.intersection(other), children=[self, other], op_type="and")

    def __or__(self, other):
        """Union operator (|) for dgzone_set."""
        return dgzonesetq(self.union(other), children=[self, other], op_type="or")

    def __add__(self, other):
        """ Concatenation operator + for dgzone_set"""
        return dgzonesetq(self.concatenation(other), children=[self, other], op_type="concat")

    def __str__(self):
        """String representation of the dgzone_set."""
        retstr = self.op_type+"\n"
        retstr += str(self.children)+"\n"
        retstr += str(self.container)
        retstr += self.notation

        return retstr

    def get_notation(self):
        """Get the notation of the dgzone_set."""
        return self.container.get_notation()

    def intersection(self, other):
        """Compute the intersection of two dgzone_sets."""
        return ext.dgzone_set.intersection(self.container, other.container, self._filtering_enabled)

    def union(self, other):
        """Compute the union of two dgzone_sets."""
        return ext.dgzone_set.set_union(self.container, other.container, self._filtering_enabled)

    # TODO return a dgzonesetq rather than the dgzone_set
    def concatenation(self, other):
        """Perform concatenation of two dgzone_sets."""
        return ext.dgzone_set.concatenation(self.container, other.container, self._filtering_enabled)

    def kleene_plus(self, min_iter = 0):
        """Perform Kleene plus operation on the dgzone_set."""
        kplus_container = ext.dgzone_set.kleene_plus(self.container, self._filtering_enabled, min_iter)
        return dgzonesetq(kplus_container, children=[self], op_type="kplus")

    def duration_restriction(self, dmin, dmax, timing_parameters=None):
        """Apply duration restriction on the dgzone_set."""
        dr_container = ext.dgzone_set.duration_restriction(self.container, dmin, dmax)
        return dgzonesetq(dr_container, children=[self], op_type="durarest", timing_parameters=timing_parameters)

    def infer_concatenation(self, index, dg1, dg2, time_interval, random=False):
        """Infer concatenation for a dgzone_set."""
        return ext.dgzone_set.infer_concatenation(self.container, index, dg1.container, dg2.container, time_interval, random)

    def infer_concatenation_zone(self, index, dg1, dg2, target_zone):
        return ext.dgzone_set.infer_concatenation_zone(self.container, index, dg1.container, dg2.container, target_zone)

    def infer_concatenation_polytope(self, index, dg1, dg2, target_polytope):
        child_zones = ext.dgzone_set.zone_graph_children_binary(self.container, index, dg1.container, dg2.container)
        child_zone1, child_zone2 = child_zones

        child_constraints_list1 = list(target_polytope.zone_constraints_list)
        child_constraints_list2 = list(target_polytope.zone_constraints_list)

        child_num_vars = target_polytope.num_vars + 1

        new_var = Variable(target_polytope.num_vars)
        parent_var1, parent_var2 = target_polytope.zone_constraints_list[-1].vars

        child_zone_constraints1 = ZoneConstraints(
            vars=[parent_var1, new_var],
            zone=child_zone1,
            expr=dg1.notation
        )
        child_zone_constraints2 = ZoneConstraints(
            vars=[new_var, parent_var2],
            zone=child_zone2,
            expr=dg2.notation
        )
        child_constraints_list1.extend([child_zone_constraints2, child_zone_constraints1])
        child_constraints_list2.extend([child_zone_constraints1, child_zone_constraints2])

        child_witness1 = PolytopeWitness(
            num_vars=child_num_vars,
            zone_constraints_list=child_constraints_list1
        )
        child_witness2 = PolytopeWitness(
            num_vars=child_num_vars,
            zone_constraints_list=child_constraints_list2
        )

        return [child_witness1, child_witness2]

    def infer_intersection_polytope(self, index, dg1, dg2, target_polytope):
        child_zones = ext.dgzone_set.zone_graph_children_binary(self.container, index, dg1.container, dg2.container)
        child_zone1, child_zone2 = child_zones

        child_constraints_list1 = list(target_polytope.zone_constraints_list)
        child_constraints_list2 = list(target_polytope.zone_constraints_list)

        child_num_vars = target_polytope.num_vars

        parent_var1, parent_var2 = target_polytope.zone_constraints_list[-1].vars

        child_zone_constraints1 = ZoneConstraints(
            vars=[parent_var1, parent_var2],
            zone=child_zone1,
            expr=dg1.notation
        )
        child_zone_constraints2 = ZoneConstraints(
            vars=[parent_var1, parent_var2],
            zone=child_zone2,
            expr=dg2.notation
        )
        child_constraints_list1.extend([child_zone_constraints2, child_zone_constraints1])
        child_constraints_list2.extend([child_zone_constraints1, child_zone_constraints2])

        child_witness1 = PolytopeWitness(
            num_vars=child_num_vars,
            zone_constraints_list=child_constraints_list1
        )
        child_witness2 = PolytopeWitness(
            num_vars=child_num_vars,
            zone_constraints_list=child_constraints_list2
        )

        return [child_witness1, child_witness2]

    def infer_union_polytope(self, index, dg1, dg2, target_polytope):
        child_zones = ext.dgzone_set.zone_graph_children_binary(self.container, index, dg1.container, dg2.container)
        child_zone_indices = self.child_zone_indices(index)

        assert len(child_zones) == 1
        assert len(child_zone_indices) == 2

        child_constraints_list = list(target_polytope.zone_constraints_list)

        child_num_vars = target_polytope.num_vars

        parent_var1, parent_var2 = target_polytope.zone_constraints_list[-1].vars

        if(child_zone_indices[0] >= 0):
            child_zone_constraints = ZoneConstraints(
                vars=[parent_var1, parent_var2],
                zone=child_zones[0],
                expr=dg1.notation
            )
        else:
            child_zone_constraints = ZoneConstraints(
                vars=[parent_var1, parent_var2],
                zone=child_zones[0],
                expr=dg2.notation
            )
        child_constraints_list.append(child_zone_constraints)

        child_witness = PolytopeWitness(
            num_vars=child_num_vars,
            zone_constraints_list=child_constraints_list
        )

        return [child_witness, child_witness]

    def infer_duration_restriction_polytope(self, index, dg1, target_polytope):
        child_zones = ext.dgzone_set.zone_graph_children_unary(self.container, index, dg1.container)

        assert len(child_zones) == 1

        parent_num_vars = target_polytope.num_vars
        parent_var1, parent_var2 = target_polytope.zone_constraints_list[-1].vars

        child_num_vars = target_polytope.num_vars
        child_constraints_list = list(target_polytope.zone_constraints_list)

        child_zone = child_zones[0]
        child_zone_constraints = ZoneConstraints(
            vars=[parent_var1, parent_var2],
            zone=child_zone,
            expr=dg1.notation
        )
        child_constraints_list.append(child_zone_constraints)

        child_witness = PolytopeWitness(
            num_vars=child_num_vars,
            zone_constraints_list=child_constraints_list
        )

        return [child_witness]

    def infer_kleene_plus(self, index, dg1, time_interval, random=False):
        """Infer Kleene plus for a dgzone_set."""
        return ext.dgzone_set.infer_kleene_plus(self.container, index, dg1.container, time_interval, random)

    def infer_kleene_plus_zone(self, index, dg1, target_zone):
        """Infer Kleene plus for a dgzone_set."""
        return ext.dgzone_set.infer_kleene_plus_zone(self.container, index, dg1.container, target_zone)

    def infer_kleene_plus_polytope(self, index, dg1, target_polytope):
        child_zones = ext.dgzone_set.zone_graph_children_unary(self.container, index, dg1.container)

        parent_num_vars = target_polytope.num_vars
        parent_var1, parent_var2 = target_polytope.zone_constraints_list[-1].vars

        cut_variables = [Variable(parent_num_vars + i) for i in range(0, len(child_zones) - 1)]
        boundary_variables = [parent_var1] + cut_variables + [parent_var2]

        child_num_vars = target_polytope.num_vars + len(cut_variables)
        parent_constraints_list = target_polytope.zone_constraints_list
        child_constraints_list = []

        for i in range(0, len(child_zones)):
            child_zone = child_zones[i]
            child_zone_constraints = ZoneConstraints(
                vars=boundary_variables[i:i+2],
                zone=child_zone,
                expr=dg1.notation
            )
            child_constraints_list.append(child_zone_constraints)

        child_witnesses = []
        for i in range(0, len(child_zones)):
            ccl = list(child_constraints_list)
            ccl[i], ccl[-1] = ccl[-1], ccl[i]
            child_witness = PolytopeWitness(
                num_vars=child_num_vars,
                zone_constraints_list=(parent_constraints_list + ccl)
            )
            child_witnesses.append(child_witness)

        return child_witnesses

    def child_zone_indices(self, index):
        return self.container.child_zone_indices(index)

    def infer(self, index, target, random=False, target_type=TargetType.POINT, witness_level = WitnessType.POINT):
        if target_type == TargetType.POINT and witness_level == WitnessType.ZONE:
            begin = target[0]
            end = target[1]
            duration = Fraction(end) - Fraction(begin)
            duration = str(duration)
            target_zone = extrat.make_rational_zone(
                [begin, end, begin, end, duration, duration],
                [True, True, True, True, True, True])
            target = target_zone
        elif target_type == TargetType.POINT and witness_level == WitnessType.POLYTOPE:
            begin = target[0]
            end = target[1]
            duration = Fraction(end) - Fraction(begin)
            duration = str(duration)
            target_zone = extrat.make_rational_zone(
                [begin, end, begin, end, duration, duration],
                [True, True, True, True, True, True])
            zone_constraints = ZoneConstraints(
                vars=[Variable(0), Variable(1)],
                zone=target_zone,
                expr=self.notation
            )
            target = PolytopeWitness(
                num_vars=2,
                zone_constraints_list = list([zone_constraints])
            )

        if self.op_type == "and":
            assert len(self.children) == 2
            child1 = self.children[0]
            child2 = self.children[1]
            if witness_level == WitnessType.POLYTOPE:
                return self.infer_intersection_polytope(index, child1, child2, target)
            return [target, target]
        elif self.op_type == "or":
            assert len(self.children) == 2
            child1 = self.children[0]
            child2 = self.children[1]
            if witness_level == WitnessType.POLYTOPE:
                return self.infer_union_polytope(index, child1, child2, target)
            return [target, target]
        elif self.op_type == "concat":
            assert len(self.children) == 2
            child1 = self.children[0]
            child2 = self.children[1]
            if witness_level == WitnessType.ZONE:
                return list(self.infer_concatenation_zone(index, child1, child2, target))
            elif witness_level == WitnessType.POLYTOPE:
                return self.infer_concatenation_polytope(index, child1, child2, target)
            else:
                return self.infer_concatenation(index, child1, child2, target, random=random)
        elif self.op_type == "kplus":
            assert len(self.children) == 1
            child = self.children[0]
            if witness_level == WitnessType.ZONE:
                return self.infer_kleene_plus_zone(index, child, target)
            elif witness_level == WitnessType.POLYTOPE:
                return self.infer_kleene_plus_polytope(index, child, target)
            else:
                return self.infer_kleene_plus(index, child, target, random=random)
        elif self.op_type == "durarest":
            assert len(self.children) == 1
            child = self.children[0]
            if witness_level == WitnessType.POLYTOPE:
                return self.infer_duration_restriction_polytope(index, child, target)
            return [target]
        elif self.op_type == "atomic":
            return []

    def create_tree(self, index, target, random=False, target_type=TargetType.POINT, witness_level=WitnessType.POINT):
        notation = self.notation
        diag_children = []

        # Type cast target to the suit the required witness level
        if target_type == TargetType.POINT and witness_level == WitnessType.ZONE:
            begin = target[0]
            end = target[1]
            duration = Fraction(end) - Fraction(begin)
            duration = str(duration)
            target_zone = extrat.make_rational_zone(
                [begin, end, begin, end, duration, duration],
                [True, True, True, True, True, True])
            target = target_zone
            target_type = TargetType.ZONE
        elif target_type == TargetType.POINT and witness_level == WitnessType.POLYTOPE:
            begin = target[0]
            end = target[1]
            duration = Fraction(end) - Fraction(begin)
            duration = str(duration)
            target_zone = extrat.make_rational_zone(
                [begin, end, begin, end, duration, duration],
                [True, True, True, True, True, True])
            zone_constraints = ZoneConstraints(
                vars=[Variable(0), Variable(1)],
                zone=target_zone,
                expr=self.notation
            )
            target = PolytopeWitness(
                num_vars=2,
                zone_constraints_list = list([zone_constraints])
            )
            target_type = TargetType.POLYTOPE

        child_targets = self.infer(index, target, target_type=target_type, random=random, witness_level=witness_level)
        child_zindices = self.child_zone_indices(index)
        assert len(child_targets) == len(child_zindices)

        if self.op_type == "kplus":
            for czindex, ctarget in zip(child_zindices, child_targets):
                child_tree = self.children[0].create_tree(czindex, ctarget, random=random, target_type=target_type, witness_level=witness_level)
                diag_children.append(child_tree)
        else:
            for czindex, ctarget, child in zip(child_zindices, child_targets, self.children):
                if czindex >= 0:
                    child_tree = child.create_tree(czindex, ctarget, random=random, target_type=target_type, witness_level=witness_level)
                    diag_children.append(child_tree)

        return diagtree(self.op_type, target, notation, diag_children, witness_level=witness_level)

    # [TODO]? Can this function be written over the diagtree?
    def infer_parameter_constraints(self, index, time_interval):
        notation = self.notation

        child_tintervals = self.infer(index, time_interval)
        child_zindices = self.child_zone_indices(index)
        assert len(child_tintervals) == len(child_zindices)

        # [TODO]? Using Python Fractions instead of gmp rationals
        # The parameter constraints list to return
        parameter_constraints = []

        if self.op_type == "durarest":
            assert len(self.timing_parameters) <= 2
            assert len(time_interval) == 2
            i = 0
            interval_duration = Fraction(time_interval[1]) - Fraction(time_interval[0])
            duration_numerator = interval_duration.numerator
            duration_denominator = interval_duration.denominator
            if len(self.timing_parameters) == 1:
                parameter = self.timing_parameters[0]
                # This is the lower bound
                constraint = parameter*duration_denominator <= duration_numerator
                parameter_constraints.append(constraint)

                # This is the upper bound
                constraint = duration_numerator <= duration_denominator*parameter
                parameter_constraints.append(constraint)
            elif len(self.timing_parameters) == 2:
                for parameter in self.timing_parameters:
                    if i == 0:
                        # This is the lower bound parameter
                        constraint = parameter*duration_denominator <= duration_numerator
                        parameter_constraints.append(constraint)
                    elif i == 1:
                        # This is the upper bound parameter
                        constraint = duration_numerator <= duration_denominator*parameter
                        parameter_constraints.append(constraint)
                    i += 1

            for czindex, ctinterval, child in zip(child_zindices, child_tintervals, self.children):
                if czindex >= 0:
                    child_parameter_constraints = child.infer_parameter_constraints(czindex, ctinterval)
                    parameter_constraints += child_parameter_constraints
        elif self.op_type == "kplus":
            for czindex, ctinterval in zip(child_zindices, child_tintervals):
                child_parameter_constraints = self.children[0].infer_parameter_constraints(czindex, ctinterval)
                parameter_constraints += child_parameter_constraints
        else:
            for czindex, ctinterval, child in zip(child_zindices, child_tintervals, self.children):
                if czindex >= 0:
                    child_parameter_constraints = child.infer_parameter_constraints(czindex, ctinterval)
                    parameter_constraints += child_parameter_constraints

        return parameter_constraints
