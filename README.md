# Chamber Flags

3D-printable firearm chamber flags for range safety and competition use, complete with parametric CAD/mesh generation scripts, ready-to-slice `.3mf` files, and print settings.

## Available Chamber Flags

| Platform / Caliber | Folder | Files | Highlights |
| --- | --- | --- | --- |
| **H&K MP5 (9×19mm)** | [`mp5-chamber-flag/`](mp5-chamber-flag/) | [`MP5_Chamber_Flag.3mf`](mp5-chamber-flag/MP5_Chamber_Flag.3mf), [`generate_mp5_chamber_flag.py`](mp5-chamber-flag/generate_mp5_chamber_flag.py), [`MP5_Chamber_Flag_Preview.png`](mp5-chamber-flag/MP5_Chamber_Flag_Preview.png) | Upright (`+Z`) tapered probe (`8.9 → 8.0 mm`), flat support-free paddle (`Z = 0`), two-color recessed `"BORING!!"` text (`#FF5E00` orange body / `#141414` black text) |
| **Grand Power Stribog SP10A3 (10mm Auto)** | [`stribog-sp10a3-chamber-flag/`](stribog-sp10a3-chamber-flag/) | [`SP10A3_Chamber_Flag.3mf`](stribog-sp10a3-chamber-flag/SP10A3_Chamber_Flag.3mf), [`generate_sp10a3_chamber_flag.py`](stribog-sp10a3-chamber-flag/generate_sp10a3_chamber_flag.py), [`SP10A3_Chamber_Flag_Preview.png`](stribog-sp10a3-chamber-flag/SP10A3_Chamber_Flag_Preview.png) | Upright (`+Z`) tapered 10mm probe (`9.8 → 8.9 mm`), `28.0 mm` receiver-clearance arm, flat support-free paddle (`Z = 0`), two-color recessed `"BORING!!"` text (`#FF5E00` orange body / `#141414` black text) |

## Recommended Print Settings (General)
- **Material:** **PETG** (Safety Orange `#FF5E00` body + Black `#141414` text; good bolt-impact toughness, Z-layer adhesion, and easy open-frame printing; avoid standard PLA or CF-filled filaments due to Z-layer brittleness under bolt impact)
- **Orientation:** Flat on the build plate (`Z = 0` face down, **no supports needed**)
- **Walls / Infill:** `5–6` perimeters and `50–100%` infill for Z-layer shear strength at the probe base
- **Cooling:** Low/minimal part-cooling fan near the upper end of your PETG nozzle temperature range for maximum layer adhesion

## Repository Structure

Each chamber flag lives in its own subfolder containing:
- Ready-to-slice `.3mf` mesh file(s)
- Parametric Python generator script
- Preview render image(s)
- Platform-specific `README.md` with dimensions and recommended print settings
