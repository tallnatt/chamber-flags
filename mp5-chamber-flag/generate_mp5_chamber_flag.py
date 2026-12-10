"""Parametric H&K MP5 (9x19mm) Chamber Flag generator.

Generates watertight, manifold STL and 3MF files ready for 3D printing
(UltiMaker Cura, FlashPrint, PrusaSlicer, Bambu Studio, MakerBot, etc.).
Designed with the flat paddle on the build plate (Z = 0) and the thick
9x19mm chamber probe rising 90 degrees (+Z) perpendicular to the paddle.
Prints with zero supports.
"""

from __future__ import annotations

import math
import os
import struct
import zipfile
from dataclasses import dataclass
from typing import List, Tuple

Vec3 = Tuple[float, float, float]
Tri = Tuple[int, int, int]


@dataclass
class Mesh:
    vertices: List[Vec3]
    triangles: List[Tri]
    tri_colors: List[int]  # 0 = Safety Orange, 1 = Black

    def verify_manifold(self) -> dict:
        """Verify mesh is watertight and manifold with positive volume."""
        edge_counts: dict[Tuple[int, int], int] = {}
        vol6 = 0.0
        for a, b, c in self.triangles:
            for u, v in ((a, b), (b, c), (c, a)):
                edge_counts[(u, v)] = edge_counts.get((u, v), 0) + 1
            ax, ay, az = self.vertices[a]
            bx, by, bz = self.vertices[b]
            cx, cy, cz = self.vertices[c]
            vol6 += (
                ax * (by * cz - bz * cy)
                - ay * (bx * cz - bz * cx)
                + az * (bx * cy - by * cx)
            )

        bad_edges = []
        for (u, v), count in edge_counts.items():
            if count != 1 or edge_counts.get((v, u), 0) != 1:
                bad_edges.append((u, v, count))

        xs = [v[0] for v in self.vertices]
        ys = [v[1] for v in self.vertices]
        zs = [v[2] for v in self.vertices]

        return {
            "vertices": len(self.vertices),
            "triangles": len(self.triangles),
            "manifold": len(bad_edges) == 0,
            "bad_edges": len(bad_edges),
            "volume_cm3": (vol6 / 6.0) / 1000.0,
            "bbox_mm": (
                round(max(xs) - min(xs), 2),
                round(max(ys) - min(ys), 2),
                round(max(zs) - min(zs), 2),
            ),
        }


def build_mp5_chamber_flag() -> Mesh:
    """Build a watertight mesh for an H&K MP5 9x19mm chamber flag.

    Coordinate frame (lying flat on print bed, Z >= 0):
    - -Y: Flag arm & wide paddle extending flat on the build plate
    - +Z: Thick 9x19mm chamber probe rising 90 degrees perpendicular to paddle
    """
    vertices: List[Vec3] = []
    triangles: List[Tri] = []
    tri_colors: List[int] = []
    v_map: dict[Vec3, int] = {}

    def add_v(x: float, y: float, z: float) -> int:
        key = (round(x, 4), round(y, 4), round(z, 4))
        idx = v_map.get(key)
        if idx is None:
            idx = len(vertices)
            vertices.append(key)
            v_map[key] = idx
        return idx

    def add_tri(a: int, b: int, c: int, color: int = 0) -> None:
        if a != b and b != c and c != a:
            triangles.append((a, b, c))
            tri_colors.append(color)

    def add_quad(a: int, b: int, c: int, d: int, color: int = 0) -> None:
        # CCW quad -> outward normal via (b-a) x (c-a)
        add_tri(a, b, c, color)
        add_tri(a, c, d, color)

    # 16-gon hub centered at (0, 0).
    # Angles run CCW starting from -Y - 45 deg (-3*pi/4) so indices 0..4
    # are the 5 vertices on the -Y side that connect seamlessly into the arm!
    N = 16
    start_angle = -3.0 * math.pi / 4.0  # -135 deg -> (-0.707, -0.707)
    angles = [start_angle + 2.0 * math.pi * k / N for k in range(N)]

    r_hub = 6.2     # 12.4 mm outer hub diameter at base
    r_probe = 4.4   # 8.8 mm chamber probe diameter (clears 9.65-9.93 mm 9x19 chamber)
    h_arm = 5.0     # 5.0 mm thick hub & arm base

    # Bottom center & inner/outer rings at Z = 0
    v_bot_center = add_v(0.0, 0.0, 0.0)
    bot_inner = [add_v(r_probe * math.cos(a), r_probe * math.sin(a), 0.0) for a in angles]
    bot_outer = [add_v(r_hub * math.cos(a), r_hub * math.sin(a), 0.0) for a in angles]

    # Top hub rings at Z = h_arm (inner ring is base of vertical probe)
    top_inner = [add_v(r_probe * math.cos(a), r_probe * math.sin(a), h_arm) for a in angles]
    top_outer = [add_v(r_hub * math.cos(a), r_hub * math.sin(a), h_arm) for a in angles]

    # Bottom cap of inner ring (normal -Z: looking from +Z, CW)
    for k in range(N):
        kn = (k + 1) % N
        add_tri(v_bot_center, bot_inner[kn], bot_inner[k])

    # Bottom annulus between inner and outer rings (normal -Z)
    for k in range(N):
        kn = (k + 1) % N
        add_quad(bot_inner[k], bot_inner[kn], bot_outer[kn], bot_outer[k])

    # Top annulus between inner and outer rings at Z = h_arm (normal +Z)
    for k in range(N):
        kn = (k + 1) % N
        add_quad(top_inner[k], top_outer[k], top_outer[kn], top_inner[kn])

    # Outer cylindrical wall of hub ONLY for k = 4..15 (leaving k = 0..3 open for the arm!)
    for k in range(4, N):
        kn = (k + 1) % N
        add_quad(bot_outer[k], bot_outer[kn], top_outer[kn], top_outer[k])

    # 2. Vertical Chamber Probe rising along +Z from top_inner (Z = 5.0 to 27.5 mm)
    # Profile: (z, radius)
    probe_profile = [
        (5.4, 4.9),   # strengthening fillet at base
        (6.4, 4.45),  # base of 9x19mm probe (8.9 mm dia)
        (16.0, 4.35), # mid shaft (8.7 mm dia)
        (24.0, 4.0),  # slight taper (8.0 mm dia)
        (26.5, 3.2),  # chamfered nose
        (27.5, 1.8),  # rounded tip
    ]
    prev_ring = top_inner
    for pz, pr in probe_profile:
        curr_ring = [add_v(pr * math.cos(a), pr * math.sin(a), pz) for a in angles]
        for k in range(N):
            kn = (k + 1) % N
            add_quad(prev_ring[k], prev_ring[kn], curr_ring[kn], curr_ring[k])
        prev_ring = curr_ring

    # Top cap of probe (normal +Z)
    v_probe_tip = add_v(0.0, 0.0, 27.8)
    for k in range(N):
        kn = (k + 1) % N
        add_tri(prev_ring[k], prev_ring[kn], v_probe_tip)

    # 3. Arm & Flag Paddle extending from indices 0..4 (going -X to +X) toward -Y.
    def make_arm_station(
        y_center: float, half_w: float, z_top: float, z_chamfer: float = 0.5
    ) -> Tuple[List[int], List[int]]:
        xs = [-half_w, -0.5 * half_w, 0.0, 0.5 * half_w, half_w]
        zs_top = [z_top - z_chamfer, z_top, z_top, z_top, z_top - z_chamfer]
        b_row = [add_v(x, y_center, 0.0) for x in xs]
        t_row = [add_v(x, y_center, zt) for x, zt in zip(xs, zs_top)]
        return b_row, t_row

    def build_boring_bitmap() -> List[List[int]]:
        """Return 7x39 bitmap (rows=X bottom-to-top, cols=Y left-to-right) for 'BORING!!'."""
        glyphs = {
            "B": [
                "11110",
                "10001",
                "10001",
                "11110",
                "10001",
                "10001",
                "11110",
            ],
            "O": [
                "01110",
                "10001",
                "10001",
                "10001",
                "10001",
                "10001",
                "01110",
            ],
            "R": [
                "11110",
                "10001",
                "10001",
                "11110",
                "10100",
                "10010",
                "10001",
            ],
            "I": [
                "111",
                "010",
                "010",
                "010",
                "010",
                "010",
                "111",
            ],
            "N": [
                "10001",
                "11001",
                "10101",
                "10011",
                "10001",
                "10001",
                "10001",
            ],
            "G": [
                "01110",
                "10001",
                "10000",
                "10111",
                "10001",
                "10001",
                "01110",
            ],
            "!": [
                "11",
                "11",
                "11",
                "11",
                "11",
                "00",
                "11",
            ],
        }
        text = "BORING!!"
        rows_str = ["" for _ in range(7)]
        for idx_ch, ch in enumerate(text):
            g = glyphs[ch]
            for r in range(7):
                if idx_ch > 0:
                    rows_str[r] += "0"
                rows_str[r] += g[r]
        base = [[1 if c == "1" else 0 for c in row] for row in rows_str]

        # Upsample 2x (14 x 78) and bridge any diagonal-only pixel corners
        # so the extruded mesh has zero non-manifold pinch edges.
        H, W = len(base), len(base[0])
        up = [[base[r // 2][c // 2] for c in range(W * 2)] for r in range(H * 2)]
        for r in range(H - 1):
            for c in range(W - 1):
                a, b = base[r][c], base[r][c + 1]
                d, e = base[r + 1][c], base[r + 1][c + 1]
                if a == 1 and e == 1 and b == 0 and d == 0:
                    up[2 * r + 1][2 * c + 2] = 1
                elif b == 1 and d == 1 and a == 0 and e == 0:
                    up[2 * r + 1][2 * c + 1] = 1
        return up

    prev_b = [bot_outer[k] for k in range(5)]
    prev_t = [top_outer[k] for k in range(5)]

    pre_paddle_stations = [
        (-9.0, 4.5, 5.0, 0.4),    # straight arm exit
        (-26.0, 4.5, 5.0, 0.4),   # arm end (clears receiver)
        (-30.0, 7.5, 4.2, 0.5),   # flare 1
        (-34.0, 10.8, 3.5, 0.5),  # flare 2
        (-38.0, 12.0, 3.2, 0.5),  # paddle start (24 mm wide)
    ]

    for y_c, hw, zt, zc in pre_paddle_stations:
        curr_b, curr_t = make_arm_station(y_c, hw, zt, zc)
        for u in range(4):
            add_quad(prev_b[u], prev_b[u + 1], curr_b[u + 1], curr_b[u])
            add_quad(prev_t[u], curr_t[u], curr_t[u + 1], prev_t[u + 1])
        add_quad(prev_b[0], curr_b[0], curr_t[0], prev_t[0])
        add_quad(prev_b[4], prev_t[4], curr_t[4], curr_b[4])
        prev_b, prev_t = curr_b, curr_t

    # Paddle body (-38.0 to -74.0): top uses the 5-col strip; left/right walls fan
    # to every gy_coord so there are zero T-junctions along x = +/-12.0!
    end_b, end_t = make_arm_station(-74.0, 12.0, 3.2, 0.5)
    for u in range(4):
        add_quad(prev_t[u], end_t[u], end_t[u + 1], prev_t[u + 1])

    # Build engraved bottom face between prev_b (y=-38) and end_b (y=-74)
    bmp = build_boring_bitmap()  # 14 rows (top-to-bottom), 78 cols (left-to-right)
    n_rows = len(bmp)            # 14
    n_cols = len(bmp[0])         # 78

    cell_x = 0.6
    cell_y = 0.4
    x_top = 0.5 * n_rows * cell_x   # +4.2
    y_left = -40.4                  # starts 2.4 mm inside -38.0

    gx_coords = [-12.0] + [-x_top + r * cell_x for r in range(n_rows + 1)] + [12.0]
    gy_coords = [-38.0] + [y_left - c * cell_y for c in range(n_cols + 1)] + [-74.0]
    nx_cells = len(gx_coords) - 1  # 16
    ny_cells = len(gy_coords) - 1  # 80

    # Left & right side walls stitched cleanly to every gy_coords[1..-1] (normal -X / +X)
    left_edge_v = [prev_b[0]] + [add_v(-12.0, y, 0.0) for y in gy_coords[1:-1]] + [end_b[0]]
    right_edge_v = [prev_b[4]] + [add_v(12.0, y, 0.0) for y in gy_coords[1:-1]] + [end_b[4]]
    for i in range(len(left_edge_v) - 1):
        # Left wall (normal -X): (-Y) x (+Z) = -X
        add_tri(left_edge_v[i], left_edge_v[i + 1], prev_t[0])
        # Right wall (normal +X): (+Z) x (-Y) = +X
        add_tri(right_edge_v[i], prev_t[4], right_edge_v[i + 1])
    add_tri(end_b[0], end_t[0], prev_t[0])
    add_tri(end_b[4], prev_t[4], end_t[4])

    # Depth map: 0.0 for flat bed, 0.6 for engraved letter cells
    depth = [[0.0 for _ in range(ny_cells)] for _ in range(nx_cells)]
    for r in range(n_rows):
        for c in range(n_cols):
            if bmp[r][c]:
                ix = r + 1
                iy = c + 1
                depth[ix][iy] = 0.6

    def cell_z(ix: int, iy: int) -> float:
        if 0 <= ix < nx_cells and 1 <= iy < ny_cells - 1:
            return depth[ix][iy]
        return 0.0

    # Create quad faces for the engraved text zone ONLY (iy = 1 .. ny_cells - 2, i.e. y in [-40.4, -71.6])
    for ix in range(nx_cells):
        x0, x1 = gx_coords[ix], gx_coords[ix + 1]
        for iy in range(1, ny_cells - 1):
            y0, y1 = gy_coords[iy], gy_coords[iy + 1]  # y0 > y1
            z = depth[ix][iy]
            v00 = add_v(x0, y0, z)
            v10 = add_v(x1, y0, z)
            v11 = add_v(x1, y1, z)
            v01 = add_v(x0, y1, z)
            add_quad(v00, v10, v11, v01, color=1 if z > 0.0 else 0)

    # Vertical walls wherever adjacent cells have different Z (colored black)
    for ix in range(nx_cells):
        x0, x1 = gx_coords[ix], gx_coords[ix + 1]
        for iy in range(1, ny_cells - 1):
            y0, y1 = gy_coords[iy], gy_coords[iy + 1]
            z = depth[ix][iy]
            zx = cell_z(ix + 1, iy)
            if zx != z:
                a0 = add_v(x1, y0, z)
                a1 = add_v(x1, y1, z)
                b1 = add_v(x1, y1, zx)
                b0 = add_v(x1, y0, zx)
                add_quad(a0, b0, b1, a1, color=1)
            zy = cell_z(ix, iy + 1)
            if zy != z:
                a0 = add_v(x0, y1, z)
                a1 = add_v(x1, y1, z)
                b1 = add_v(x1, y1, zy)
                b0 = add_v(x0, y1, zy)
                add_quad(a0, a1, b1, b0, color=1)
            if iy == 1 and z != 0.0:
                a0 = add_v(x0, y0, 0.0)
                a1 = add_v(x1, y0, 0.0)
                b1 = add_v(x1, y0, z)
                b0 = add_v(x0, y0, z)
                add_quad(a0, a1, b1, b0, color=1)

    # Stitch y = -38.0 (prev_b: 5 verts at [-12,-6,0,+6,+12]) to y = -40.4 (17 verts in gx_coords)
    # gx_coords: 0:-12, 1..7:-4.2..-0.6, 8:0.0, 9..15:+0.6..+4.2, 16:+12
    y_top_margin = gy_coords[1]   # -40.4
    y_bot_margin = gy_coords[-2]  # -71.6
    top_gv = [add_v(x, y_top_margin, 0.0) for x in gx_coords]
    bot_gv = [add_v(x, y_bot_margin, 0.0) for x in gx_coords]

    # Top margin (y=-38.0 -> -40.4, normal -Z)
    top_fans = [
        (prev_b[0], prev_b[1], top_gv[1]),
        (prev_b[0], top_gv[1], top_gv[0]),
    ]
    for i in range(1, 8):
        top_fans.append((prev_b[1], top_gv[i + 1], top_gv[i]))
    top_fans.append((prev_b[1], prev_b[2], top_gv[8]))
    top_fans.append((prev_b[2], prev_b[3], top_gv[8]))
    for i in range(8, 15):
        top_fans.append((prev_b[3], top_gv[i + 1], top_gv[i]))
    top_fans.extend([
        (prev_b[3], prev_b[4], top_gv[16]),
        (prev_b[3], top_gv[16], top_gv[15]),
    ])
    for a, b, c in top_fans:
        add_tri(a, b, c)

    # Bottom margin (y=-71.6 -> -74.0, normal -Z)
    bot_fans = [
        (bot_gv[0], bot_gv[1], end_b[0]),
        (bot_gv[1], end_b[1], end_b[0]),
    ]
    for i in range(1, 8):
        bot_fans.append((bot_gv[i], bot_gv[i + 1], end_b[1]))
    bot_fans.append((bot_gv[8], end_b[2], end_b[1]))
    bot_fans.append((bot_gv[8], end_b[3], end_b[2]))
    for i in range(8, 15):
        bot_fans.append((bot_gv[i], bot_gv[i + 1], end_b[3]))
    bot_fans.extend([
        (bot_gv[15], bot_gv[16], end_b[3]),
        (bot_gv[16], end_b[4], end_b[3]),
    ])
    for a, b, c in bot_fans:
        add_tri(a, b, c)

    prev_b, prev_t = end_b, end_t

    tail_stations = [
        (-77.5, 10.2, 3.2, 0.5),  # rounded tip 1
        (-80.0, 6.5, 3.2, 0.5),   # rounded tip 2
    ]

    for y_c, hw, zt, zc in tail_stations:
        curr_b, curr_t = make_arm_station(y_c, hw, zt, zc)
        for u in range(4):
            add_quad(prev_b[u], prev_b[u + 1], curr_b[u + 1], curr_b[u])
            add_quad(prev_t[u], curr_t[u], curr_t[u + 1], prev_t[u + 1])
        add_quad(prev_b[0], curr_b[0], curr_t[0], prev_t[0])
        add_quad(prev_b[4], prev_t[4], curr_t[4], curr_b[4])
        prev_b, prev_t = curr_b, curr_t

    # Close the outer paddle end cap at y = -80.0 (normal -Y)
    for u in range(4):
        add_quad(prev_b[u], prev_b[u + 1], prev_t[u + 1], prev_t[u])

    return Mesh(vertices=vertices, triangles=triangles, tri_colors=tri_colors)


def write_binary_stl(mesh: Mesh, path: str) -> None:
    """Write a binary STL file."""
    header = b"HK MP5 9x19mm Chamber Flag (90-deg Upright Probe) - mm".ljust(80, b"\x00")[:80]
    with open(path, "wb") as f:
        f.write(header)
        f.write(struct.pack("<I", len(mesh.triangles)))
        for a, b, c in mesh.triangles:
            ax, ay, az = mesh.vertices[a]
            bx, by, bz = mesh.vertices[b]
            cx, cy, cz = mesh.vertices[c]
            ux, uy, uz = bx - ax, by - ay, bz - az
            vx, vy, vz = cx - ax, cy - ay, cz - az
            nx = uy * vz - uz * vy
            ny = uz * vx - ux * vz
            nz = ux * vy - uy * vx
            length = math.sqrt(nx * nx + ny * ny + nz * nz)
            if length > 0:
                nx, ny, nz = nx / length, ny / length, nz / length
            f.write(
                struct.pack(
                    "<12fH",
                    nx, ny, nz,
                    ax, ay, az,
                    bx, by, bz,
                    cx, cy, cz,
                    0,
                )
            )


def write_3mf(mesh: Mesh, path: str) -> None:
    """Write a standard 3MF archive (supported by UltiMaker Cura, Bambu, Prusa, etc.)."""
    content_types = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
        '  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml" />\n'
        '  <Default Extension="model" ContentType="http://schemas.ms-package.3dmanufacturing-3dmodel+xml" />\n'
        '</Types>\n'
    ).replace("schemas.ms-package", "schemas.microsoft.com/3dmanufacturing")
    # Use exact official 3MF content type
    content_types = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
        '  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml" />\n'
        '  <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml" />\n'
        '</Types>\n'
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        '  <Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel" />\n'
        '</Relationships>\n'
    )

    verts_xml = "\n".join(
        f'          <vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}" />'
        for x, y, z in mesh.vertices
    )
    tris_xml = "\n".join(
        f'          <triangle v1="{a}" v2="{b}" v3="{c}" pid="2" p1="{col}" />'
        for (a, b, c), col in zip(mesh.triangles, mesh.tri_colors)
    )
    model_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">\n'
        '  <metadata name="Title">H&amp;K MP5 9x19mm Chamber Flag</metadata>\n'
        '  <resources>\n'
        '    <basematerials id="2">\n'
        '      <base name="Safety Orange" displaycolor="#FF5E00" />\n'
        '      <base name="Black" displaycolor="#141414" />\n'
        '    </basematerials>\n'
        '    <object id="1" type="model" pid="2" pindex="0">\n'
        '      <mesh>\n'
        '        <vertices>\n'
        f'{verts_xml}\n'
        '        </vertices>\n'
        '        <triangles>\n'
        f'{tris_xml}\n'
        '        </triangles>\n'
        '      </mesh>\n'
        '    </object>\n'
        '  </resources>\n'
        '  <build>\n'
        '    <item objectid="1" />\n'
        '  </build>\n'
        '</model>\n'
    )

    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("3D/3dmodel.model", model_xml)


def main() -> None:
    out_dir = os.path.dirname(os.path.abspath(__file__))
    mesh = build_mp5_chamber_flag()
    stats = mesh.verify_manifold()
    print("Mesh verification:", stats)
    if not stats["manifold"] or stats["volume_cm3"] <= 0:
        raise RuntimeError(f"Invalid mesh generated: {stats}")

    stl_path = os.path.join(out_dir, "MP5_Chamber_Flag.stl")
    threemf_path = os.path.join(out_dir, "MP5_Chamber_Flag.3mf")
    write_binary_stl(mesh, stl_path)
    write_3mf(mesh, threemf_path)
    print(f"Wrote {stl_path} ({os.path.getsize(stl_path)} bytes)")
    print(f"Wrote {threemf_path} ({os.path.getsize(threemf_path)} bytes)")


if __name__ == "__main__":
    main()
