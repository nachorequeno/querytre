import timedrel.timedrel_ext_rational as ext

import matplotlib.pyplot as plt

from matplotlib.axes import Axes
from matplotlib.figure import Figure

import io

from PIL import Image

# [TODO] Decide if we want to use overloading of getitem for duration restriction and modal operations

class zoneset(object):
    """docstring for zoneset"""
    def __init__(self, data=None):
        super(zoneset, self).__init__()
        if data == None:
            self.container = ext.zone_set()
        else:
            self.container = data

    def __iter__(self):
        return iter(self.container)

    def __and__(self, other):
        return zoneset.intersection(self, other)

    def __or__(self, other):
        return zoneset.union(self, other)

    def __invert__(self, other):
        return zoneset.complementation(self)

    def __nonzero__(self):
        return not zoneset.empty(self)

    def __ge__(self, other):
        return zoneset.includes(self, other)

    def __le__(self, other):
        return zoneset.includes(other, self)

    def __eq__(self, other):
        return zoneset.includes(self, other) and zoneset.includes(other, self)

    def add2(self, values, signs):
        args = [ext.lower_bound(*item) if i % 2 == 0 else ext.upper_bound(*item) for i, item in enumerate(zip(values, signs))]
        zone_i = ext.zone.make(*args)
        self.container.add(zone_i)

    # [TODO] We cannot directly pass rationals from Python to C++
    def add(self, bmin, bmax, emin, emax, dmin, dmax):
        self.container.add(ext.zone.make(ext.geq(bmin), ext.lt(bmax),ext.gt(emin), ext.leq(emax), ext.gt(dmin), ext.leq(dmax)))

    def union(self, other):
        return zoneset.union(self, other)

    def intersect(self, other):
        return zoneset.intersection(self, other)

    def restrict(self, lower, upper):
        return zoneset.duration_restriction(self, lower, upper)

    def concatenate(self, other):
        return zoneset.concatenation(self, other)

    def includes(self, other):
        return ext.includes(self.container, other.container)

    def iterate(self):
        return zoneset.transitive_closure(self)

    def empty(self):
        return self.container.empty()

    # Python default float is C++ double
    def get_as_float(self):
        from .zonesetf import zoneset as zonesetf
        return zonesetf(self.container.get_as_python_float())

    def time_robustness_translation(self, t, tp, s, e):
        return ext.time_robustness_translation(self.container, t, tp, s, e)

    @classmethod
    def from_periods(cls, periods, anchor=None):

        zset = zoneset()

        if anchor == None:
            func = zset.container.add_from_period_string
        elif anchor == "rise":
            func = zset.container.add_from_period_rise_anchor_string
        elif anchor == "fall":
            func = zset.container.add_from_period_fall_anchor_string
        elif anchor == "both":
            func = zset.container.add_from_period_both_anchor_string
        elif anchor == "none":
            func = zset.container.add_from_period_both_anchor_string
        else:
            raise Exception(r"Unknown anchor: Options are {none, rise, fall, both}")

        for (begin, end) in periods:
            func(begin, end)

        return zset

    @classmethod
    def from_dataframe(cls, df, predicate, anchor=None):
        def collect(df, predicate):
            def _collect(df, predicate):
                value = False
                for row in df.itertuples():
                    if predicate(row) != value:
                        value = not value
                        yield(row.Index)

                if value:
                    yield(df.iloc[-1].Index)

            value = False
            begin = end = None
            for ts in _collect(df, predicate):
                if value:
                    end = ts
                    yield (begin, end)
                else:
                    begin = ts
                value = not value

        return cls.from_periods(collect(df, predicate), anchor)



    @classmethod
    def union(cls, first, *others):
        result = first.container
        for other in others:
            result = ext.union(result, other.container)

        return zoneset(result)

    @classmethod
    def intersection(cls, first, *others):
        result = first.container
        for other in others:
            result = ext.intersection(result, other.container)

        return zoneset(result)

    # We cannot directly pass lower and upper bounds as rationals
    # Pass them as strings of form "1/2" or "1/10"
    @classmethod
    def duration_restriction(cls, zset, lower, upper):
        return zoneset(ext.duration_restriction(zset.container, lower, upper))

    @classmethod
    def complementation(cls, zset):
        return zoneset(ext.complementation(zset.container))

    @classmethod
    def set_difference(cls, first, second):
        return zoneset(ext.set_difference(first.container, second.container))

    @classmethod
    def concatenation(cls, first, *others):
        result = first.container
        for other in others:
            result = ext.concatenation(result, other.container)

        return zoneset(result)

    @classmethod
    def transitive_closure(cls, zset):
        return zoneset(ext.transitive_closure(zset.container))

    # We cannot directly pass lower and upper bounds as rationals
    # Pass them as strings of form "1/2" or "1/10"
    @classmethod
    def modal_diamond(cls, zset, relation, lower, upper):
        if relation == "meets" or relation == "A":
            return zoneset(ext.diamond_meets(zset.container, lower, upper))
        elif relation == "met_by" or relation == "Ai":
            return zoneset(ext.diamond_met_by(zset.container, lower, upper))
        elif relation == "starts" or relation == "B":
            return zoneset(ext.diamond_starts(zset.container, lower, upper))
        elif relation == "started_by" or relation == "Bi":
            return zoneset(ext.diamond_started_by(zset.container, lower, upper))
        elif relation == "finishes" or relation == "E":
            return zoneset(ext.diamond_finishes(zset.container, lower, upper))
        elif relation == "finished_by" or relation == "Ei":
            return zoneset(ext.diamond_finished_by(zset.container, lower, upper))
        else:
            raise ValueError("Unknown relation")

    # We cannot directly pass lower and upper bounds as rationals
    # Pass them as strings of form "1/2" or "1/10"
    @classmethod
    def modal_box(cls, zset, relation, lower, upper):
        if relation == "meets" or relation == "A":
            return zoneset(ext.box_meets(zset.container, lower, upper))
        elif relation == "met_by" or relation == "Ai":
            return zoneset(ext.box_met_by(zset.container, lower, upper))
        elif relation == "starts" or relation == "B":
            return zoneset(ext.box_starts(zset.container, lower, upper))
        elif relation == "started_by" or relation == "Bi":
            return zoneset(ext.box_started_by(zset.container, lower, upper))
        elif relation == "finishes" or relation == "E":
            return zoneset(ext.box_finishes(zset.container, lower, upper))
        elif relation == "finished_by" or relation == "Ei":
            return zoneset(ext.box_finished_by(zset.container, lower, upper))
        else:
            raise ValueError("Unknown relation")

    def __str__(self):
        return str(self.container)

    def __repr__(self):
        return f"zonesetq({str(self.container)})"

    # [TODO] Cannot directly pass lower and upper bounds as rationals
    def plot_zones(self, fig: Figure = None) -> Axes:
        '''
        Function to plot zones
        '''
        def get_values(zone) -> tuple[int, ...]:
            bminv = zone.bmin().value
            bmaxv = zone.bmax().value
            eminv = zone.emin().value
            emaxv = zone.emax().value
            dminv = zone.dmin().value
            dmaxv = zone.dmax().value
            return (bminv, bmaxv, eminv, emaxv, dminv, dmaxv)

        def get_signs(zone) -> tuple[bool, ...]:
            bmins = zone.bmin().sign
            bmaxs = zone.bmax().sign
            emins = zone.emin().sign
            emaxs = zone.emax().sign
            dmins = zone.dmin().sign
            dmaxs = zone.dmax().sign
            return (bmins, bmaxs, emins, emaxs, dmins, dmaxs)

        def draw_lines(b: float, bp: float, e: float, ep: float, d: float, dp: float, formatos: tuple[int, ...],
                    ax: Axes) -> None:

            # In montre, 0 means strict (b < t), and 1 means not strict (b <= t)
            # Line styles: '--' == 'dashed, '--' == 'solid'
            # line_styles = {0: '--', 1: '-'}
            line_styles = {0: 'dashed', 1: 'solid'}
            styles = [line_styles[fmt] for fmt in formatos]

            xmin, xmax = ax.get_xlim()
            ymin, ymax = ax.get_ylim()

            # Diagonals
            # dp_line = [b + dp, bp + dp]  # Top diagonal
            # d_line = [b + d, bp + d]  # Bottom diagonal
            # x = [b, bp]

            x = [xmin, xmax]
            dp_line = [x[0] + dp, x[1] + dp]  # Top diagonal
            d_line = [x[0] + d, x[1] + d]  # Bottom diagonal

            ax.plot(x, d_line, color='b', linestyle=styles[4])
            ax.plot(x, dp_line, color='b', linestyle=styles[5])

            # Vertical lines
            #ax.vlines(x=b, ymin=min(e, d_line[0]), ymax=max(ep, dp_line[1]), color='r', linestyle=styles[0])
            #ax.vlines(x=bp, ymin=min(e, d_line[0]), ymax=max(ep, dp_line[1]), color='r', linestyle=styles[1])

            ax.vlines(x=b, ymin=ymin, ymax=ymax, color='g', linestyle=styles[0])
            ax.vlines(x=bp, ymin=ymin, ymax=ymax, color='g', linestyle=styles[1])

            # Horizontal lines
            # ax.hlines(y=e, xmin=b, xmax=bp, color='g', linestyle=styles[2])
            # ax.hlines(y=ep, xmin=b, xmax=bp, color='g', linestyle=styles[3])

            ax.hlines(y=e, xmin=xmin, xmax=xmax, color='r', linestyle=styles[2])
            ax.hlines(y=ep, xmin=xmin, xmax=xmax, color='r', linestyle=styles[3])

            # Set axis limits
            # plt.xlim(0, bp + dp)
            # plt.ylim(0, bp + dp)

        def fill_polygon(b: float, bp: float, e: float, ep: float, d: float, dp: float, ax: Axes) -> None:

            # Polygon has, as maximum, six points.
            # Polygon points:
            p1 = (b, e)
            p2 = (b, b + dp)
            p3 = (ep - dp, ep)
            p4 = (bp, ep)
            p5 = (bp, bp + d)
            p6 = (e - d, e)

            # Set of points. Sets are used in order to prevent duplicated points
            lp = [p1, p2, p3, p4, p5, p6]

            xs = [x[0] for x in lp]
            ys = [x[1] for x in lp]

            ax.fill(xs, ys, color='grey')

        def plot_2D(values, signs, fig: Figure = None) -> Axes:
            if fig is None:
                fig = plt.figure()

            ax_list = fig.axes
            if ax_list is None or len(ax_list) == 0:
                ax = fig.add_subplot(111)
            else:
                ax = ax_list[0]

            b, bp, e, ep, d, dp = values
            formats = (int(signs[0]), int(signs[1]), int(signs[2]), int(signs[3]), int(signs[4]), int(signs[5]))

            draw_lines(b, bp, e, ep, d, dp, formats, ax)
            fill_polygon(b, bp, e, ep, d, dp, ax)

            return ax

        if fig is None:
            fig = plt.figure()

        ax_list = fig.axes
        if ax_list is None or len(ax_list) == 0:
            ax = fig.add_subplot(111)
        else:
            ax = ax_list[0]

        zones = self.container

        min_bs = (get_values(zone)[0] for zone in zones)
        max_bs = (get_values(zone)[1] for zone in zones)
        min_es = (get_values(zone)[2] for zone in zones)
        max_es = (get_values(zone)[3] for zone in zones)

        min_x, max_x = min(min_bs), max(max_bs)
        min_y, max_y = min(min_es), max(max_es)
        ax.set_xlim((0, max_x)) # min_x
        ax.set_ylim((0, max_y)) # min_y

        for zone in zones:
            plot_2D(get_values(zone), get_signs(zone), fig=fig)

        return ax

    @classmethod
    def plot_zones_alpha(self, zones=None, fig: Figure = None, color="black") -> Axes:
        """
        Plot zones, including degenerate zones (lines and points).
        """

        def get_values(zone) -> tuple[int, ...]:
            return (
                zone.bmin().value,
                zone.bmax().value,
                zone.emin().value,
                zone.emax().value,
                zone.dmin().value,
                zone.dmax().value
            )

        def get_signs(zone) -> tuple[bool, ...]:
            return (
                zone.bmin().sign,
                zone.bmax().sign,
                zone.emin().sign,
                zone.emax().sign,
                zone.dmin().sign,
                zone.dmax().sign
            )

        def draw_zone(
            b: float, bp: float,
            e: float, ep: float,
            d: float, dp: float,
            formatos: tuple[int, ...],
            ax: Axes
        ) -> None:

            line_styles = {0: 'dashed', 1: 'solid'}
            styles = [line_styles[fmt] for fmt in formatos]

            # Six vertices of the zone
            points = [
                (b, e),
                (b, b + dp),
                (ep - dp, ep),
                (bp, ep),
                (bp, bp + d),
                (e - d, e)
            ]

            # Remove consecutive duplicate vertices
            vertices = []
            for p in points:
                if not vertices or p != vertices[-1]:
                    vertices.append(p)

            # Remove duplicated closing vertex
            if len(vertices) > 1 and vertices[0] == vertices[-1]:
                vertices.pop()

            # Remove remaining duplicates
            vertices = list(dict.fromkeys(vertices))

            if not vertices:
                return

            # Single point
            if len(vertices) == 1:
                ax.plot(
                    *vertices[0],
                    marker='o',
                    markersize=3,
                    color=color,
                    linestyle='None',
                    zorder=5
                )
                return

            # Calculate polygon area using the shoelace formula
            area = abs(sum(
                vertices[i][0] * vertices[(i + 1) % len(vertices)][1]
                - vertices[(i + 1) % len(vertices)][0] * vertices[i][1]
                for i in range(len(vertices))
            )) / 2

            scale = max(
                1.0,
                max(abs(c) for p in vertices for c in p)
            )
            tolerance = 1e-12 * scale**2

            # Degenerate zone: line
            if area <= tolerance:

                p1, p2 = max(
                    (
                        (p1, p2)
                        for i, p1 in enumerate(vertices)
                        for p2 in vertices[i + 1:]
                    ),
                    key=lambda pair: (
                        (pair[0][0] - pair[1][0])**2
                        + (pair[0][1] - pair[1][1])**2
                    )
                )

                ax.plot(
                    [p1[0], p2[0]],
                    [p1[1], p2[1]],
                    color=color,
                    linewidth=2.5,
                    solid_capstyle='round',
                    zorder=5
                )
                return

            # Normal polygon
            ax.fill(
                [p[0] for p in vertices],
                [p[1] for p in vertices],
                color='grey',
                alpha=0.3,
                zorder=1
            )

            # Draw actual boundary segments
            edges = [
                ((b, e), (b, b + dp), styles[0]),
                ((b, b + dp), (ep - dp, ep), styles[5]),
                ((ep - dp, ep), (bp, ep), styles[3]),
                ((bp, ep), (bp, bp + d), styles[1]),
                ((bp, bp + d), (e - d, e), styles[4]),
                ((e - d, e), (b, e), styles[2])
            ]

            for p1, p2, style in edges:
                ax.plot(
                    [p1[0], p2[0]],
                    [p1[1], p2[1]],
                    color=color,
                    linestyle=style,
                    linewidth=1.2,
                    zorder=2
                )

        # Create or reuse figure
        if fig is None:
            fig = plt.figure()

        if fig.axes:
            ax = fig.axes[0]
        else:
            ax = fig.add_subplot(111)

        if zones is None:
            zones = list(self.container.get_as_python_float())
        else:
            zones = zones.get_as_python_float()

        if not zones:
            return ax

        # Plot all zones
        for zone in zones:
            values = get_values(zone)
            signs = tuple(int(s) for s in get_signs(zone))

            draw_zone(*values, signs, ax)

        # Autoscale based on plotted geometry
        ax.relim()
        ax.autoscale_view()

        # Ensure non-singular limits
        xmin, xmax = ax.get_xlim()
        ymin, ymax = ax.get_ylim()

        if xmin == xmax:
            ax.set_xlim(xmin - 0.5, xmax + 0.5)

        if ymin == ymax:
            ax.set_ylim(ymin - 0.5, ymax + 0.5)

        ax.set_aspect('equal', adjustable='datalim')

        return ax


    def display(self):
        # Crear el gráfico y dibujar las zonas
        fig, ax = plt.subplots()
        self.plot_zones(fig)

        # Mostrar el gráfico
        plt.show()

    @classmethod
    def get_image_alpha(self, list_zoneset=None, colors=None):
        if list_zoneset is None or colors is None:
            return self.get_image()

        fig, ax = plt.subplots()

        for zoneset, color in zip(list_zoneset, colors):
            self.plot_zones_alpha(zones=zoneset, fig=fig, color=color)

        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        buf.seek(0)

        # Open the image using Pillow
        image = Image.open(buf)

        return image


    def get_image(self):
        # Crear el gráfico y dibujar las zonas
        fig, ax = plt.subplots()
        self.plot_zones_alpha(fig)

        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        buf.seek(0)

        # Open the image using Pillow
        image = Image.open(buf)

        return image
