# Grand Power Stribog SP10A3 (10mm Auto) Chamber Flag

3D-printable chamber flag for the **Grand Power Stribog SP10A3 (10mm Auto)**, featuring an upright 10mm chamber probe, flat support-free paddle, and two-color recessed `"BORING!!"` text.

## Files
- [`SP10A3_Chamber_Flag.3mf`](SP10A3_Chamber_Flag.3mf) — Ready-to-slice two-color 3MF mesh (Safety Orange `#FF5E00` body + Black `#141414` recessed text)
- [`generate_sp10a3_chamber_flag.py`](generate_sp10a3_chamber_flag.py) — Parametric Python script to generate and verify the mesh
- [`SP10A3_Chamber_Flag_Preview.png`](SP10A3_Chamber_Flag_Preview.png) — 3D preview render

## Design Specs
- **Overall bounding box:** `24.0 × 88.8 × 32.6 mm`
- **Mesh:** Watertight manifold (`2,141` vertices, `4,278` triangles, `7.19 cm³` volume)
- **Chamber probe:** Upright (`+Z`), `27.6 mm` tall above the `5.0 mm` arm base, tapering from `9.8 mm` to `8.9 mm` diameter with a base fillet and rounded nose to seat cleanly in a 10mm Auto (`10.80 mm` base / `10.74 mm` neck, `25.2 mm` case length) chamber without binding
- **Arm clearance:** `28.0 mm` straight arm (`9.0 mm` wide) from chamber centerline to clear the Stribog's monolithic upper receiver and ejection port before flaring to the `24.0 mm` paddle
- **Text:** `"BORING!!"` (`8.4 × 31.2 mm`, `0.6 mm` recessed) on the outward-facing `Z = 0` paddle surface opposite the probe

## Recommended Print Settings
- **Material:** **PETG** (Safety Orange `#FF5E00` body + Black `#141414` text; avoid standard PLA or CF-filled filaments due to Z-layer brittleness under bolt impact)
- **Orientation:** Flat on the build plate (`Z = 0` face down, **no supports needed**)
- **Walls / Infill:** `5–6` perimeters and `50–100%` infill for Z-layer shear strength at the probe base
- **Cooling:** Low/minimal part-cooling fan near the upper end of your PETG nozzle temperature range for maximum layer adhesion

## Preview
![Grand Power Stribog SP10A3 Chamber Flag Preview](SP10A3_Chamber_Flag_Preview.png)
