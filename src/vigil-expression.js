// The eight existing face controls are shared by both body meshes. Apply
// once after d3FacePose so a fresh blink, eye style, flinch and effort are
// always the foundation. We never move the skull, the gaze target or hair.
// Each side stores the mouth corner, inner brow and outer brow in mm,
// followed by the fraction of the current eye opening to retain.
const D3_VIGIL_EXPRESSION=Object.freeze({
 idle:[-.18,-.26,.54,.97, .79,-.49,1.50,.99],
 focus:[.25,-3.65,1.26,.752, -2.30,-4.10,1.23,.794],
 victory:[3.51,2.11,1.82,.768, 4.22,1.60,3.60,.856],
 defeated:[-2.73,3.80,-3.20,.025, -3.95,3.20,-3.40,.025]
});
function d3VigilMood(actor,mood,strength=1){
 const face=actor?.userData?.face;
 if(!face||face.size!==8||!Object.hasOwn(D3_VIGIL_EXPRESSION,mood)||!Number.isFinite(strength)||strength<=0)return false;
 const pose=D3_VIGIL_EXPRESSION[mood],weight=Math.min(1,strength);
 for(let i=0;i<=4;i+=4){
  const side=i?'R':'L';
  face.get('facemouth'+side).bone.position.y+=pose[i]*weight*.001;
  face.get('facebrowinner'+side).bone.position.y+=pose[i+1]*weight*.001;
  face.get('facebrowouter'+side).bone.position.y+=pose[i+2]*weight*.001;
  const eye=face.get('faceeye'+side);
  const open=eye.bone.scale.y;
  eye.bone.scale.y=Math.max(.025*eye.scale.y,open*(1+(pose[i+3]-1)*weight));
 }
 return true;
}
