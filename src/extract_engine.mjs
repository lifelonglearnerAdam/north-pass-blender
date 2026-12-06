// Run with the position-only MIT upstream checkout as argv[2]. Output to stdout.
// Export unique BufferGeometry once; keep instance matrices and original part IDs.
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {gzipSync} from 'node:zlib';
const repo=resolve(process.argv[2]);
const mod=async s=>import(pathToFileURL(resolve(repo,s)).href);
const THREE=await mod('vendor/three.module.js');
const {createMaterials}=await mod('src/materials.js');
const {buildEngine}=await mod('src/assembly.js');
const mats=createMaterials(); const root=buildEngine(mats);root.updateMatrixWorld(true);
const geometries=[], uses=[], seen=new Map();
const enc=a=>Buffer.from(a.buffer,a.byteOffset,a.byteLength).toString('base64');
const matNames=new Map(Object.entries(mats).filter(([k,v])=>v?.isMaterial).map(([k,v])=>[v,k]));
const records={};let tris=0;
for(const part of root.children){
  part.traverse(o=>{
    if(!o.isMesh)return;
    const g=o.geometry,p=g.getAttribute('position'), index=g.index?.array??Uint32Array.from({length:p.count},(_,i)=>i);
    const mat=Array.isArray(o.material)?o.material[0]:o.material;
    const name=matNames.get(mat)||mat.name||('mat_'+mat.color.getHexString());
    records[name]??={color:mat.color.toArray(),metal:mat.metalness??0,rough:mat.roughness??0.5,emissive:mat.emissive?.toArray()??[0,0,0]};
    if(!seen.has(g)){seen.set(g,geometries.length);geometries.push({v:enc(new Float32Array(p.array)),i:enc(new Uint32Array(index))});}
    const num=o.isInstancedMesh?o.count:1;
    // Omit tiny high-count fasteners only; the exterior structure and platforms survive at shot distance.
    if(num>128 && /bolt|screw|rivet/i.test(o.name))return;
    const transforms=new Float32Array(16*num), m=new THREE.Matrix4();
    for(let k=0;k<num;k++){if(o.isInstancedMesh){o.getMatrixAt(k,m);m.premultiply(o.matrixWorld);}else{m.copy(o.matrixWorld);} transforms.set(m.elements,k*16);}
    uses.push({part:part.userData.partId??part.name,mat:name,g:seen.get(g),m:enc(transforms)});tris+=index.length*num/3;
  });
}
console.error('engine:',uses.length,'mesh records,',geometries.length,'unique buffers,',tris,'triangles');
process.stdout.write(gzipSync(JSON.stringify({source:'33d59e3e0b6808477b7815800aa2a1599b4c79bb',materials:records,geometries,uses})));
