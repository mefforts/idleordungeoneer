// Expressions follow the existing visual cycle. None of these timings drive work.
// Each row gives the rise, peak and end of effort, strength and an occasional
// eyelid close on the recovery. A second stroke can share the same row.
const D3_LABOR_EXPRESSION=Object.freeze({
  mine:    [.39,.616,.83,.94, .894],
  forge:   [.41,.624,.79,.85, .892],
  wood:    [.34,.607,.84,1,   .918],
  fletch:  [.18,.484,.78,.67, .872],
  ward:    [.10,.317,.52,.49, .906, .56,.74,.86,.69],
  rune:    [.10,.509,.91,.72, .057],
  scavenge:[.24,.540,.77,.89, .084],
  clean:   [.07,.331,.46,.47, .876, .48,.63,.81,.54],
  polish:  [.35,.620,.82,.74, .882]
});

function d3LaborExpressionCue(q,phase,working,still,reaction){
  const row=D3_LABOR_EXPRESSION[q.kind];
  if(!row||!Number.isFinite(phase)||still)return null;
  const reward=reaction?.key===q.key&&Number.isFinite(reaction.age)&&reaction.duration>0&&
    reaction.age>=0&&reaction.age<reaction.duration;
  if(!working&&!reward)return null;
  const envelope=(v,a,b,c)=>{
    const f=Math.min(1,Math.max(0,v<=b?(v-a)/(b-a):(c-v)/(c-b)));
    return f*f*(3-2*f);
  };
  let effort=working?row[3]*envelope(phase,row[0],row[1],row[2]):0;
  if(working&&row.length>5)effort+=row[8]*envelope(phase,row[5],row[6],row[7]);
  const age=reward?reaction.age/reaction.duration:0;
  const smile=reward?envelope(age,0,.26,.93):0;
  const lift=smile*(1-.9*effort);
  // Close once every three or four strokes, never on an impact or reward.
  const cycle=q.lastFrame?.cycle??0;
  const blink=working&&!reward&&(cycle%7===3||cycle%7===6);
  const lid=blink?Math.max(0,1-Math.abs(phase-row[4])/.053):0;
  const turn=reward&&reaction.variant?1:-1;
  return {effort:effort*(1-.78*smile),smile,lift,lid,turn,stamp:[lid,smile,turn].join('/')};
}

function d3LaborExpression(q,cue){
  const g=q.hero;
  if(!g?.userData?.face?.size)return;
  const {effort=0,smile=0,lift=0,lid=0,turn=0}=cue||{};
  // d3FacePose re-establishes the selected eyes and all original facial
  // offsets before any expression is applied. Its blink midpoint is 3.18.
  d3FacePose(g,3.18+.115*(1-lid),.43*effort,0,!lid);
  d3VigilMood(g,'idle',.92*(1-Math.max(effort,smile)));
  if(effort)d3VigilMood(g,'focus',effort);
  if(smile)d3VigilMood(g,'victory',smile);

  if(!lift)return;
  const head=g.userData.labor?.bones.get('head');
  if(!head)return;
  // A brief chin lift opens the face during the bonus, after the existing
  // animated head pose. Restore that exact quaternion once rendered.
  const prior=q.bonusHead??={bone:head,base:head.quaternion.clone(),active:false};
  if(!prior.active)prior.base.copy(head.quaternion);
  prior.active=true;
  head.quaternion.copy(prior.base);
  head.rotateX(-.132*lift);
  head.rotateY(-.084*lift);
  head.rotateZ(turn*.048*lift);
}

function d3LaborExpressionRestore(q){
  const prior=q.bonusHead;
  if(!prior?.active)return;
  prior.bone.quaternion.copy(prior.base);
  prior.bone.updateMatrixWorld(true);
  prior.active=false;
}
