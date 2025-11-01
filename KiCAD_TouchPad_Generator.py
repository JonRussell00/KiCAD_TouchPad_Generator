# This program is free software: you can redistribute it and/or modify it under
# the terms of the GNU General Public License as published by the Free Software
# Foundation, either version 3 of the License, or (at your option) any later 
# version.
#
# This program is distributed in the hope that it will be useful, but WITHOUT 
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
# FOR A PARTICULAR PURPOSE. See the GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License along with
# this program. If not, see <https://www.gnu.org/licenses/>.
#
# Written by Jon Russell 2025

import sys
import math
from typing import List, Tuple, Dict, Any

# Run in KiCAD Shell
# Usage: python KiCAD_TouchPad_Generator.py <nx> <ny> <x_mm> <y_mm> <gap_mm>
#   e.g. python KiCAD_TouchPad_Generator.py 17 6 85 28 0.5

def diamond_points(cx: float, cy: float, w: float, h: float, vertex: str = "none") -> List[Tuple[float, float]]:
    # Return polygon points (in mm) for a diamond or border triangle.
    # Points order: top, right, bottom, left; optionally one moved to center to create triangles.
    
    pts = [
        (cx, cy + h/2.0),   # top
        (cx + w/2.0, cy),   # right
        (cx, cy - h/2.0),   # bottom
        (cx - w/2.0, cy),   # left
    ]
    # Amend diamond shapes on the ends of rows and columns to triangles by moving one of the verticies to the center of the shape.  
    if vertex == 'bottom':
        pts[0] = (cx, cy)  
    elif vertex == 'top':
        pts[2] = (cx, cy)
    elif vertex == 'left':
        pts[3] = (cx, cy)
    elif vertex == 'right':
        pts[1] = (cx, cy)
    return pts


def generate_geometry(nx: int, ny: int, x_mm: float, y_mm: float, gap_mm: float) -> List[Dict[str, Any]]:
    # Returns list of dicts with: { 'i','j','kind','poly','top','bottom','col_key' }
    # kind is 'column' or 'row'. col_key is the i index for column shapes, else None.
    
    # Double counts 
    nx2 = nx * 2
    ny2 = ny * 2

    # Grid spacing (center-to-center) in mm
    x_grid_spacing = x_mm / nx2
    y_grid_spacing = y_mm / ny2

    # Diamond width/height in mm
    diamond_width = (x_grid_spacing * 2.0) - (gap_mm * math.sqrt(2.0))
    diamond_height = (y_grid_spacing * 2.0) - (gap_mm * math.sqrt(2.0))

    shapes: List[Dict[str, Any]] = []

    def top_bottom(points: List[Tuple[float, float]]) -> Tuple[Tuple[float, float], Tuple[float, float]]:
        # In KiCad's coordinate system, visually "top" has the smaller Y value.
        top_pt = min(points, key=lambda p: p[1])
        bot_pt = max(points, key=lambda p: p[1])
        return top_pt, bot_pt

    for i in range(nx2 + 1):
        for j in range(ny2 + 1):
            cx = (i) * x_grid_spacing
            cy = (j) * y_grid_spacing
            if (j + 1) % 2 == 1:
                # These are columns
                if (i) % 2 == 1:
                    if j == 0:
                        poly = diamond_points(cx, cy, diamond_width, diamond_height, 'top')
                    elif j == ny2:
                        poly = diamond_points(cx, cy, diamond_width, diamond_height, 'bottom')
                    else:
                        poly = diamond_points(cx, cy, diamond_width, diamond_height, 'none')
                    t, b = top_bottom(poly)
                    shapes.append({
                        'i': i,
                        'j': j,
                        'kind': 'column',
                        'col_key': i,
                        'poly': poly,
                        'top': t,
                        'bottom': b,
                    })
            else:
                # These are rows
                if (i) % 2 == 0:
                    if i == 0:
                        poly = diamond_points(cx, cy, diamond_width, diamond_height, 'left')
                    elif i == nx2:
                        poly = diamond_points(cx, cy, diamond_width, diamond_height, 'right')
                    else:
                        poly = diamond_points(cx, cy, diamond_width, diamond_height, 'none')
                    t, b = top_bottom(poly)
                    shapes.append({
                        'i': i,
                        'j': j,
                        'kind': 'row',
                        'col_key': None,
                        'row_key': j,
                        'poly': poly,
                        'top': t,
                        'bottom': b,
                    })
    return shapes


def fmt_xy(x: float, y: float) -> str:
    # KiCad expects decimal mm
    return f"(xy {x:.6f} {y:.6f})"


def write_kicad_pcb(file_path: str, x_mm: float, y_mm: float, shapes: List[Dict[str, Any]] ):
    lines: List[str] = []
    lines.append('(kicad_pcb (version 20240108) (generator "diamondpattern_kicad.py")')
    lines.append('  (general)')
    lines.append('  (paper "A4")')
    lines.append('  (layers')
    lines.append('    (0 "F.Cu" signal)')
    lines.append('    (31 "B.Cu" signal)')
    #lines.append('    (44 "Edge.Cuts" user)')
    lines.append('  )')
    lines.append('  (setup')
    lines.append('    (pad_to_mask_clearance 0)')
    lines.append('    (aux_axis_origin 0 0)')
    lines.append('    (grid_origin 0 0)')
    lines.append('  )')

    # Build nets
    # Columns: one net per column (COL1..COLk)
    col_indices = sorted({ s['col_key'] for s in shapes if s['kind']=='column' })
    col_net_map: Dict[int, Tuple[int, str]] = {}
    next_net_id = 1
    for idx, col_i in enumerate(col_indices, start=1):
        name = f"/COL{idx}"
        col_net_map[col_i] = (next_net_id, name)
        next_net_id += 1
    # Rows: one net per row (ROW1.. COLk)
    row_indices = sorted({ s['row_key'] for s in shapes if s['kind']=='row' })
    row_net_map: Dict[int, Tuple[int, str]] = {}
    for idx, row_j in enumerate(row_indices, start=1):
        name = f"/ROW{idx}"
        row_net_map[row_j] = (next_net_id, name)
        next_net_id += 1

    lines.append('  (net 0 "")')
    for _col_i, (nid, nname) in col_net_map.items():
        lines.append(f'  (net {nid} "{nname}")')
    for _row_j, (nid, nname) in row_net_map.items():
        lines.append(f'  (net {nid} "{nname}")')

    # Board outline on Edge.Cuts
    # lines.append(f'  (gr_rect (start 0 0) (end {x_mm:.6f} {y_mm:.6f}) (layer "Edge.Cuts") (stroke (width 0.100000) (type solid)) (fill none))')

    # Zones on F.Cu, one per shape, assigned to column net or row net
    for s in shapes:
        if s['kind'] == 'column':
            net_id, net_name = col_net_map[s['col_key']]
        else:
            net_id, net_name = row_net_map[s['row_key']]
        lines.append(f'  (zone (net {net_id}) (net_name "{net_name}") (layer "F.Cu") (hatch edge 0.500000)')
        lines.append('    (connect_pads (clearance 0.200000))')
        lines.append('    (min_thickness 0.150000)')
        lines.append('    (fill yes')
        lines.append('        (thermal_gap 0.25)')
        lines.append('        (thermal_bridge_width 0.25)')
        lines.append('        (smoothing fillet)')
        lines.append('        (radius 0.25)')
        lines.append('    )')  
        lines.append('    (polygon')
        lines.append('      (pts')
        for (x, y) in s['poly']:
            lines.append(f'        {fmt_xy(x, y)}')
        lines.append('      )')
        lines.append('    )')
        lines.append('  )')

    # Column interconnects: vias at top/bottom and B.Cu segments between neighbors
    via_size = 0.6
    via_drill = 0.3
    seg_width = 0.25
    # inset amount to move vias inside the polygon vertically (mm)
    via_inset = 0.6
    # group by column key
    from collections import defaultdict
    col_groups: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
    for s in shapes:
        if s['kind'] == 'column':
            col_groups[s['col_key']].append(s)
    for col_i, group in col_groups.items():
        group_sorted = sorted(group, key=lambda s: s['j'])
        net_id, _net_name = col_net_map[col_i]
        # emit vias per shape: first only bottom, last only top, middle both
        for idx_g, s in enumerate(group_sorted):
            tx, ty = s['top']
            bx, by = s['bottom']
            # inset inward vertically: top moves down (+in y), bottom moves up (-in y)
            tix, tiy = tx, ty + via_inset
            bix, biy = bx, by - via_inset
            if idx_g == 0:
                # topmost element: only bottom via to connect downward
                lines.append(f'  (via (at {bix:.6f} {biy:.6f}) (size {via_size:.6f}) (drill {via_drill:.6f}) (layers "F.Cu" "B.Cu") (net {net_id}))')
            elif idx_g == len(group_sorted) - 1:
                # bottommost element: only top via to connect from above
                lines.append(f'  (via (at {tix:.6f} {tiy:.6f}) (size {via_size:.6f}) (drill {via_drill:.6f}) (layers "F.Cu" "B.Cu") (net {net_id}))')
            else:
                # middle elements: both
                lines.append(f'  (via (at {tix:.6f} {tiy:.6f}) (size {via_size:.6f}) (drill {via_drill:.6f}) (layers "F.Cu" "B.Cu") (net {net_id}))')
                lines.append(f'  (via (at {bix:.6f} {biy:.6f}) (size {via_size:.6f}) (drill {via_drill:.6f}) (layers "F.Cu" "B.Cu") (net {net_id}))')
        # emit segments between bottom of prev and top of next (use inset points)
        for a, b in zip(group_sorted[:-1], group_sorted[1:]):
            ax, ay = a['bottom']
            bx, by = b['top']
            # inset corresponding endpoints vertically
            aix, aiy = ax, ay - via_inset
            bix, biy = bx, by + via_inset
            lines.append(f'  (segment (start {aix:.6f} {aiy:.6f}) (end {bix:.6f} {biy:.6f}) (width {seg_width:.6f}) (layer "B.Cu") (net {net_id}))')

    # Row interconnects: F.Cu segments connecting adjacent shapes using horizontal inset
    row_groups: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
    for s in shapes:
        if s['kind'] == 'row':
            row_groups[s['row_key']].append(s)
    for row_j, group in row_groups.items():
        group_sorted = sorted(group, key=lambda s: s['i'])
        net_id, _net_name = row_net_map[row_j]
        # For each adjacent pair, connect right-inset of left shape to left-inset of right shape
        for a, b in zip(group_sorted[:-1], group_sorted[1:]):
            # determine left/right extreme points from polygons
            a_left = min(a['poly'], key=lambda p: p[0])
            a_right = max(a['poly'], key=lambda p: p[0])
            b_left = min(b['poly'], key=lambda p: p[0])
            # inset horizontally
            a_rx, a_ry = a_right[0] - via_inset, a_right[1]
            b_lx, b_ly = b_left[0] + via_inset, b_left[1]
            lines.append(f'  (segment (start {a_rx:.6f} {a_ry:.6f}) (end {b_lx:.6f} {b_ly:.6f}) (width {seg_width:.6f}) (layer "F.Cu") (net {net_id}))')

    lines.append(')')

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(lines))


def main():
    if len(sys.argv) != 6:
        print("Usage: python KiCAD_TouchPad_Generator.py <nx> <ny> <x_mm> <y_mm> <gap_mm>")
        print("  nx = number of columns in touch pad grid")
        print("  ny = number of rows in touch pad grid")
        print("  x_mm = x dimension in mm")
        print("  y_mm = y dimension in mm")
        print("  gap_mm = the gap betwean electrodes in mm")
        print("e.g:")
        print("  python KiCAD_TouchPad_Generator.py 8 6 64 48 0.5")
        print("Output file: diamond_pattern.kicad_pcb")
        sys.exit(1)

    nx = int(sys.argv[1])
    ny = int(sys.argv[2])
    x_mm = float(sys.argv[3])
    y_mm = float(sys.argv[4])
    gap_mm = float(sys.argv[5])

    shapes = generate_geometry(nx, ny, x_mm, y_mm, gap_mm)
    out_file = 'diamond_pattern.kicad_pcb'
    write_kicad_pcb(out_file, x_mm, y_mm, shapes)
    num_cols = len({ s['col_key'] for s in shapes if s['kind']=='column' })
    num_rows = len([s for s in shapes if s['kind']=='row'])
    print(f"Wrote {out_file} with {len(shapes)} zones on F.Cu; {num_cols} column nets with vias+segments")


if __name__ == "__main__":
    main()
