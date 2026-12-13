#!/usr/bin/env python3
"""Audit a .blend for the Roblox mesh rules that actually reject imports.

Run inside Blender, not the system Python:

    blender --background model.blend --python tools/audit_blender_asset.py
    blender --background model.blend --python tools/audit_blender_asset.py -- --max-tris 8000

Checks per mesh object:
  - triangles <= --max-tris (default 20000, the Roblox per-mesh ceiling)
  - no non-manifold or boundary edges (watertight)
  - no loose vertices or edges
  - one UV layer, and its coordinates stay inside 0..1
  - object scale applied (1, 1, 1)
  - at most 4 vertex-group influences per vertex
  - at most one material slot (warning: Roblox gives each mesh one material)
  - base at Z=0 (warning: Roblox re-centres the pivot, so seating uses Size.Y / 2)

Exit code 1 when a check fails, so a build script can gate on it.
"""

from __future__ import annotations

import argparse
import sys

import bmesh
import bpy


def parse_args() -> argparse.Namespace:
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-tris", type=int, default=20_000)
    ap.add_argument("--json", action="store_true", help="print one JSON object")
    return ap.parse_args(argv)


def mesh_stats(obj: bpy.types.Object) -> dict:
    me = obj.data
    tris = sum(max(len(p.vertices) - 2, 0) for p in me.polygons)

    bm = bmesh.new()
    bm.from_mesh(me)
    non_manifold = sum(1 for e in bm.edges if not e.is_manifold)
    loose_verts = sum(1 for v in bm.verts if not v.link_edges)
    loose_edges = sum(1 for e in bm.edges if not e.link_faces)
    bm.free()

    uv_layers = len(me.uv_layers)
    uv_outside = 0
    if uv_layers and me.uv_layers.active:
        uv = me.uv_layers.active.data
        for loop in uv:
            if not (0.0 <= loop.uv.x <= 1.0 and 0.0 <= loop.uv.y <= 1.0):
                uv_outside += 1

    over_four = 0
    for v in me.vertices:
        influences = sum(1 for g in v.groups if g.weight > 1e-4)
        if influences > 4:
            over_four += 1

    base_z = min((obj.matrix_world @ v.co).z for v in me.vertices)
    return {
        "name": obj.name,
        "triangles": tris,
        "non_manifold_edges": non_manifold,
        "loose_vertices": loose_verts,
        "loose_edges": loose_edges,
        "uv_layers": uv_layers,
        "uv_outside": uv_outside,
        "scale": tuple(round(float(v), 6) for v in obj.scale),
        "material_slots": len(obj.material_slots),
        "vertices_over_4_influences": over_four,
        "base_z": round(float(base_z), 6),
    }


def main() -> int:
    args = parse_args()
    failures: list[str] = []
    warnings: list[str] = []
    rows: list[dict] = []

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    if not meshes:
        print("FAIL no mesh objects in this .blend")
        return 1

    for obj in sorted(meshes, key=lambda o: o.name):
        s = mesh_stats(obj)
        rows.append(s)

        if s["triangles"] > args.max_tris:
            failures.append(f"{s['name']}: {s['triangles']} triangles > {args.max_tris}")
        if s["non_manifold_edges"]:
            failures.append(f"{s['name']}: {s['non_manifold_edges']} non-manifold/boundary edges")
        if s["loose_vertices"] or s["loose_edges"]:
            failures.append(f"{s['name']}: {s['loose_vertices']} loose vertices, "
                            f"{s['loose_edges']} loose edges")
        if s["uv_layers"] > 1:
            failures.append(f"{s['name']}: {s['uv_layers']} UV layers (Roblox allows 1)")
        if s["uv_layers"] == 0:
            warnings.append(f"{s['name']}: no UV layer (only valid for an untextured mesh)")
        if s["uv_outside"]:
            failures.append(f"{s['name']}: {s['uv_outside']} UV loops outside 0..1")
        if any(abs(v - 1.0) > 1e-4 for v in s["scale"]):
            failures.append(f"{s['name']}: scale {s['scale']} not applied")
        if s["vertices_over_4_influences"]:
            failures.append(f"{s['name']}: {s['vertices_over_4_influences']} vertices with "
                            f"more than 4 influences")
        if s["material_slots"] > 1:
            warnings.append(f"{s['name']}: {s['material_slots']} material slots; "
                            f"Roblox gives one material per mesh, so split or atlas")
        if abs(s["base_z"]) > 1e-3:
            warnings.append(f"{s['name']}: base at Z={s['base_z']}, not 0; Roblox re-centres the "
                            f"pivot, so seat with CFrame.Y = Size.Y / 2 after import")

    if args.json:
        import json
        print(json.dumps({"meshes": rows, "failures": failures, "warnings": warnings}, indent=2))
    else:
        for s in rows:
            print(f"{s['name']}: tris={s['triangles']} non_manifold={s['non_manifold_edges']} "
                  f"uv_layers={s['uv_layers']} uv_outside={s['uv_outside']} "
                  f"scale={s['scale']} influences>4={s['vertices_over_4_influences']} "
                  f"materials={s['material_slots']} base_z={s['base_z']}")
        for w in warnings:
            print(f"WARN {w}")
        for f in failures:
            print(f"FAIL {f}")

    print(f"{len(rows)} mesh(es) | {len(failures)} failure(s) | {len(warnings)} warning(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
