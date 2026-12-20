// Export posed robot geometry as world-space triangles (metres, y up) for
// scripts/drawing.py (sheet 1) and scripts/sheets.py (sheets 2-5).
//
// The GLBs are converted from the URDF / MJCF sources listed in CREDITS.md.
// Run where `three` is installed:
//   node scripts/export_geometry.mjs <models-dir> <out-dir>
//   python scripts/drawing.py <out-dir>/links.json
//   python scripts/sheets.py <out-dir>
// f1tenth.json comes from a procedural three.js model rather than a GLB, so it is not produced here.
import fs from "node:fs";
import path from "node:path";
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";

const [modelsDir, outDir = "."] = process.argv.slice(2);

const loader = new GLTFLoader();
loader.setMeshoptDecoder(MeshoptDecoder);
await MeshoptDecoder.ready;
function load(file) {
  return new Promise((resolve, reject) => {
    const b = fs.readFileSync(path.join(modelsDir, file));
    loader.parse(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength), "", resolve, reject);
  });
}

// Meshes are tagged with the nearest animated joint above them ("base" if none), and each
// animated joint gets its world pivot and axis. Everything is exported at the zero pose;
// the drawing scripts pose the robots with SVG rotations about those pivots.
const ROBOTS = {
  go2: { file: "go2.glb", axis: "y", joints: ["FL", "FR", "RL", "RR"].flatMap((l) => [`${l}_thigh`, `${l}_calf`]) },
  so100: { file: "so100.glb", axis: "x", joints: ["Upper_Arm", "Lower_Arm", "Wrist_Pitch_Roll"] },
  a0509: { file: "a0509.glb", axis: "z", joints: ["link_2", "link_3", "link_5"] },
};
const AXES = { x: new THREE.Vector3(1, 0, 0), y: new THREE.Vector3(0, 1, 0), z: new THREE.Vector3(0, 0, 1) };

function dump(root, file, cfg, tag = () => null) {
  root.updateMatrixWorld(true);
  const named = new Set(cfg.joints);
  const linkOf = (o) => {
    for (let q = o; q; q = q.parent) if (named.has(q.name)) return q.name;
    return "base";
  };
  const meshes = [];
  root.traverse((o) => {
    if (!o.isMesh) return;
    const box = new THREE.Box3().setFromObject(o);
    if (box.max.length() > 5 || box.min.length() > 5) return; // a degenerate fragment left by mesh simplification
    const g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry;
    const p = g.attributes.position;
    const v = new THREE.Vector3();
    const tris = [];
    for (let i = 0; i < p.count; i++) {
      v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld);
      tris.push(+v.x.toFixed(5), +v.y.toFixed(5), +v.z.toFixed(5));
    }
    meshes.push({ link: tag(o) ?? linkOf(o), tris });
  });
  const joints = {};
  for (const name of cfg.joints) {
    const o = root.getObjectByName(name);
    joints[name] = {
      p: new THREE.Vector3().setFromMatrixPosition(o.matrixWorld).toArray().map((x) => +x.toFixed(5)),
      axis: AXES[cfg.axis].clone().transformDirection(o.matrixWorld).toArray().map((x) => +x.toFixed(4)),
    };
  }
  fs.writeFileSync(path.join(outDir, file), JSON.stringify({ meshes, joints }));
  console.log(`${file}: ${meshes.length} meshes, joints ${Object.keys(joints).join(" ")}`);
}

// Sheet 1: MiR100 with the A0509 on its deck, behind centre.
const [mir, arm] = await Promise.all([load("mir100.glb"), load("a0509.glb")]);
const rig = new THREE.Group();
rig.add(mir.scene, arm.scene);
arm.scene.position.set(-0.16, 0.352, 0);
const ARM = { ...ROBOTS.a0509, joints: ["base_link", "link_1", ...ROBOTS.a0509.joints, "link_4", "link_6"] };
dump(rig, "links.json", ARM, (o) => (mir.scene.getObjectById(o.id) ? "mir" : null));

// Sheets 2, 4, 5
for (const [name, cfg] of Object.entries(ROBOTS)) dump((await load(cfg.file)).scene, `${name}.json`, cfg);
