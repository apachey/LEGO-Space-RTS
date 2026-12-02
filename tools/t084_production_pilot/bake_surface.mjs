// Bake a loader Mesh's affine transform without losing its orientation parity.
// Three.js handles reflected draw calls in its renderer; flattened GLB geometry
// has no remaining negative transform and must encode that parity in indices.
export function bakedCornerOrder(determinant) {
 if (!Number.isFinite(determinant) || Math.abs(determinant)<1e-12) throw Error('Singular/nonfinite source frame');
 return determinant<0 ? [0,2,1] : [0,1,2];
}
export function assertFacing(vertices,normals) {
 for(let j=0;j<vertices.length;j+=9) {
  const u=[0,1,2].map(i=>vertices[j+3+i]-vertices[j+i]);
  const v=[0,1,2].map(i=>vertices[j+6+i]-vertices[j+i]);
  const c=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];
  const d=c.reduce((a,x,i)=>a+x*(normals[j+i]+normals[j+3+i]+normals[j+6+i]),0);
  if(d < -1e-8) throw Error('Baked winding opposes outward normals');
 }
}
