# Desert GIS Substation – 3D model + walkthrough

- `substation.glb` – model (Y-up, metres, ~240 m × 115 m). Named nodes for your platform:
  `MainGISBuilding`, `ControlBuilding`, `AuxBuilding`, `Transformer_ET1_ET2` … `Transformer_ET7_ET8`,
  `FireWalls`, `GISDucts`, `SwitchyardGantries/Insulators/Busbars`, `ReactorGroup_*`, `CapBank_1-5`,
  `PerimeterWall`, `GuardTowers`, `LightPoles`, `Label_ET1`…`Label_ET8`, etc.
- `substation_colliders.json` – 2D footprints used for walk collision.
- `index.html` – first-person walkthrough / orbit overview / guided tour (serve over HTTP: `python3 -m http.server`).
- `tools/build_substation.py` – regenerates the GLB (`pip install trimesh numpy pillow`). Edit coordinates there to refine.
