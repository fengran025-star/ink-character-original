"""Read evaluated Blender meshes. Report self/pair hits, visible seams and relative motion."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


def evaluated(name, deps):
    obj = bpy.context.scene.objects[name].evaluated_get(deps)
    if obj.type != 'MESH':
        raise TypeError(name+" must resolve to a mesh")
    geo = obj.to_mesh()
    try:
        geo.calc_loop_triangles()
        if not geo.loop_triangles:
            raise ValueError(name+" has no triangles")
        xyz = np.empty(len(geo.vertices)*3, dtype=np.float32)
        geo.vertices.foreach_get("co", xyz)
        mat = np.array(obj.matrix_world)
        world = xyz.reshape(-1, 3) @ mat[:3, :3].T + mat[:3, 3]
        ids = np.empty(len(geo.loop_triangles)*3, dtype=np.int32)
        geo.loop_triangles.foreach_get("vertices", ids)
        tri = ids.reshape(-1, 3)
        tree = BVHTree.FromPolygons(world.tolist(), tri.tolist(), all_triangles=True)
        return tree, world, tri, hashlib.sha256(ids.tobytes()).hexdigest()
    finally:
        obj.to_mesh_clear()


def segment(a,b):
    points=[]
    for A,B in [(a,b),(b,a)]:
        p=B[:,0]; e=B[:,1]-p; f=B[:,2]-p
        N=np.cross(e,f)
        delta=A-p[:,None,:]
        d=np.einsum('ij,ikj->ik',N,delta)
        d2=np.roll(d,-1,1)
        t=d/np.where(np.abs(d-d2)>1e-9,d-d2,1.)
        Q=A+(np.roll(A,-1,1)-A)*t[:,:,None]
        inside=(d*d2<=0.)&(np.abs(d-d2)>1.e-9)
        for i in range(3):
           y=B[:,i];z=B[:,(i+1)%3]-y
           inside&=np.einsum('ij,ikj->ik',np.cross(N,z),Q-y[:,None,:])>=-1.e-6
        points.append(np.where(inside[:,:,None],Q,np.nan))
    P=np.concatenate(points,axis=1)
    ok=np.isfinite(P[:,:,0])
    take=ok.sum(1)>=2
    if not take.any():return np.empty((0,2,3))
    a,b=ok.argmax(1),5-ok[:,::-1].argmax(1)
    L=np.arange(len(P))
    return np.stack([P[L,a],P[L,b]],axis=1)[take]


def read_pass(file, deps):
    data = json.loads(file.read_text(encoding="utf-8-sig"))
    W, H = data["width"], data["height"]
    img = np.empty((H, W), dtype=np.int32)
    if len(data["rows"]) != H:
        raise ValueError("Missing scanlines")
    for y, runs in enumerate(data["rows"]):
        if not runs or runs[0][0] != 0:
            raise ValueError("Runs must start at x=0")
        for (x, c), (end, _) in zip(runs, runs[1:]+[[W, 0]]):
            if not 0 <= x < end <= W:
                raise ValueError("Invalid run")
            img[y, x:end] = c
    camera = bpy.context.scene.camera
    if not camera:
        raise ValueError("An active camera is required for the ID test")
    cam = camera.evaluated_get(deps)
    # This input assumes an uncropped square-pixel camera pass.
    projection = cam.calc_matrix_camera(deps, x=W, y=H)
    return img, np.array(projection @ cam.matrix_world.normalized().inverted())


def projected(P, ids, a, b, rect):
    img, clip = ids
    H, W = img.shape
    x0, y0, x1, y1 = rect or (0, 0, W, H)
    if not (0 <= x0 < x1 <= W and 0 <= y0 < y1 <= H):
        raise ValueError("Invalid ROI")
    if not len(P):
        return None
    proj = P @ clip[:, :3].T + clip[:, 3]
    # Segments crossing the eye plane have no usable full projection.
    proj = proj[(proj[:, :, 3] > 1e-8).all(axis=1)]
    if not len(proj):
        return None
    u = (proj[:, :, :2]/proj[:, :, 3:]*[.5, -.5]+.5)*[W, H]
    length = np.linalg.norm(u[:, 1]-u[:, 0], axis=1)
    steps = np.ceil(length/.66).astype(int).clip(1, 1000)
    j = np.repeat(np.arange(len(u)), steps)
    s = ((np.arange(len(j))-np.repeat(steps.cumsum()-steps, steps)+.5)/steps[j])[:, None]
    xy = (1.-s)*u[j, 0]+s*u[j, 1]
    X, Y = xy.astype(int).T
    ok = (X >= x0+1) & (X < x1-1) & (Y >= y0+1) & (Y < y1-1)
    X, Y = X.clip(1, W-2), Y.clip(1, H-2)
    def present(k):
        return np.any([img[Y+l, X+h] == k for l in (-1, 0, 1) for h in (-1, 0, 1)], axis=0)
    yes = ok & present(a) & present(b)
    amount = float((length/steps)[j[yes]].sum())
    return {"px": round(amount, 2), "review": amount >= .62,
            "box": [int(X[yes].min()), int(Y[yes].min()), int(X[yes].max()),
                    int(Y[yes].max())] if yes.any() else None}


def crossings(left, right, mm, ids, numbers, roi):
    tree, pts, tri, _ = left
    other, xyz, idx, _ = right
    hits = tree.overlap(other)
    if tree is other:
        hits = [(i, j) for i, j in hits if i < j and not set(tri[i]).intersection(tri[j])]
    result = {"pairs": len(hits), "segments": 0, "visible": None}
    if not hits:
        return result
    i, j = np.asarray(hits).T
    segments = segment(pts[tri[i]]*mm, xyz[idx[j]]*mm)
    result["segments"] = len(segments)
    result["sample_triangles"] = hits[:6]
    if len(segments):
        result["bounds_mm"] = [a(segments, axis=(0, 1)).round(3).tolist() for a in (np.min, np.max)]
        if tree is not other and ids is not None:
            result["visible"] = projected(segments/mm, ids, *numbers, roi)
    return result


def motion(history, mesh, transform, mm):
    _, vertices, _, signature = mesh
    T = np.asarray(transform)
    current = (vertices @ T[:3, :3].T + T[:3, 3])*mm
    if history and (history[-1][0] != signature or history[-1][1].shape != current.shape):
        raise ValueError("Motion requires stable vertex and triangle indices")
    result = None
    if len(history) == 2:
        older, previous = history[0][1], history[1][1]
        delta = current-previous
        step = np.linalg.norm(delta, axis=1)
        second = np.linalg.norm(delta-previous+older, axis=1)
        i = int(np.argmax(second))
        result = dict(vertex=i, second_mm=round(float(second[i]), 5),
                      rms_mm=round(float(np.sqrt(np.mean(second**2))), 5),
                      step_mm=round(float(step.max()), 5))
        history.pop(0)
    history.append((signature, current))
    return result


def inspect(job, folder):
    scene = bpy.context.scene
    mm = float(job.get("mm_per_unit", 1000*scene.unit_settings.scale_length))
    if not math.isfinite(mm) or mm <= 0:
        raise ValueError("mm_per_unit must be positive")
    pairs = job.get("pairs", [])
    tracks = job.get("track", [])
    names = sorted({n for pair in pairs for n in pair}.union(tracks))
    if not names:
        raise ValueError("Choose at least one mesh")
    frames = job.get("frames", [scene.frame_current])
    if not frames or any(not isinstance(f, int) for f in frames):
        raise ValueError("frames must contain integer scene frame numbers")
    if tracks and (not job.get("anchor") or any(b-a != 1 for a,b in zip(frames, frames[1:]))):
        raise ValueError("Motion requires an anchor object and consecutive frames")
    passes = job.get("passes", {})
    lookup = job.get("ids", {})
    if passes:
        values = [lookup[n] for n in {v for pair in pairs for v in pair}]
        if len(values) != len(set(values)) or any(v <= 0 for v in values):
            raise ValueError("Mask IDs must be unique positive integers")
    history = {n: [] for n in tracks}
    output = {"fps": scene.render.fps/scene.render.fps_base, "mm_per_unit": mm, "frames": []}
    original = (scene.frame_current, scene.frame_subframe)
    try:
        for frame in frames:
            scene.frame_set(frame)
            deps = bpy.context.evaluated_depsgraph_get()
            cache = {name: evaluated(name, deps) for name in names}
            summary = {"frame": frame, "meshes": {k: {"triangles": len(m[2]), "indices": m[3]}
                                                 for k, m in cache.items()}, "checks": [], "motion": {}}
            file = passes.get(str(frame))
            ids = read_pass(folder/file, deps) if file else None
            for a, b in pairs:
                row = crossings(cache[a], cache[b], mm, ids, (lookup.get(a), lookup.get(b)), job.get("roi"))
                summary["checks"].append(dict(a=a, b=b, **row))
            if tracks:
                anchor = scene.objects[job["anchor"]].evaluated_get(deps)
                matrix = anchor.matrix_world.inverted()
                for name in tracks:
                    summary["motion"][name] = motion(history[name], cache[name], matrix, mm)
            output["frames"].append(summary)
    finally:
        scene.frame_set(original[0], subframe=original[1])
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    if args.out.exists():
        raise FileExistsError(args.out)
    result = inspect(json.loads(args.spec.read_text(encoding="utf-8-sig")), args.spec.resolve().parent)
    with args.out.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2, allow_nan=False)
