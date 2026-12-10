# H&K MP5 (9×19mm) Chamber Flag

3D-printable chamber flag for the **H&K MP5 (9×19mm)**, featuring an upright chamber probe, flat support-free paddle, and two-color recessed `"BORING!!"` text.

## Files
- [`MP5_Chamber_Flag.3mf`](MP5_Chamber_Flag.3mf) — Ready-to-slice two-color 3MF mesh (Safety Orange `#FF5E00` body + Black `#141414` recessed text)
- [`generate_mp5_chamber_flag.py`](generate_mp5_chamber_flag.py) — Parametric Python script to generate and verify the mesh
- [`MP5_Chamber_Flag_Preview.png`](MP5_Chamber_Flag_Preview.png) — 3D preview render

## Design Specs
- **Overall bounding box:** `24.0 × 86.2 × 27.8 mm`
- **Mesh:** Watertight manifold (`2,141` vertices, `4,278` triangles, `6.43 cm³` volume)
- **Chamber probe:** Upright (`+Z`), `22.8 mm` tall above the `5.0 mm` arm base, tapering from `8.9 mm` to `8.0 mm` diameter with a base fillet and rounded nose to clear a 9×19mm fluted MP5 chamber without binding
- **Text:** `"BORING!!"` (`8.4 × 31.2 mm`, `0.6 mm` recessed) on the outward-facing `Z = 0` paddle surface opposite the probe

## Recommended Print Settings
- **Material:** **PETG** (Safety Orange `#FF5E00` body + Black `#141414` text; avoid standard PLA or CF-filled filaments due to Z-layer brittleness under bolt impact)
- **Orientation:** Flat on the build plate (`Z = 0` face down, **no supports needed**)
- **Walls / Infill:** `5–6` perimeters and `50–100%` infill for Z-layer shear strength at the probe base
- **Cooling:** Low/minimal part-cooling fan near the upper end of your PETG nozzle temperature range for maximum layer adhesion

## Preview
![H&K MP5 Chamber Flag Preview](MP5_Chamber_Flag_Preview.png)
