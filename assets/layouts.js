/* 电动工具知识图谱 — 全景总览全量多形态布局（零依赖）
 * 所有形态共用同一棵「层级」树，且 100% 铺开全部节点（25404 个），仅改变坐标与辅助线。
 * window.GraphLayouts.compute(mode, info) → { [id]: {x,y} }
 * window.GraphLayouts.drawGuides(mode, info, ctx) → 在节点/边之前绘制轮廓辅助线
 * 坐标系以画布中心为原点（app.js 的 tx/ty 负责居中）；尺寸固定，与视口无关，便于位图缓存。
 */
(function(){
'use strict';
const TAU=Math.PI*2;
const RAD=4600;          // 极坐标形态的最大半径
const BOX_W=6800, BOX_H=4200; // 矩形/树状形态的总面积（≈ 2856 万 px²，约 32 px²/节点间距）
const FISH_Y=1500;            // 鱼骨图纵向平衡偏移（产品大类节点最多，向下展开更深）
const GOLDEN=2.399963229728653;

// van der Corput 基 2 低差异序列：在任意前缀内都能均匀铺满扇区/矩形，避免聚团
function vdc(i){
  let r=0,f=0.5;
  while(i>0){ r+=f*(i&1); i>>=1; f*=0.5; }
  return r;
}
function finite(x,d){ return Number.isFinite(x)?x:(d||0); }

// 构建一次性的全图层级上下文（每个形态计算只调用一次）
function context(info){
  const byId=info.byId||{}, ids=(info.ids||[]).filter(id=>byId[id]);
  const children=info.treeChildren||{}, count=info.treeCount||{};
  const tops=(info.TOP_CATS||[]).filter(t=>byId[t.id]);
  const subsByTop={}, descByTop={}, descBySub={}, levelBuckets={0:[],1:[],2:[],3:[],4:[],5:[]};
  const seen=new Set();
  function walk(id,topId,topSubId,out){
    if(seen.has(id)) return;
    seen.add(id);
    const lv=Math.min(5,Math.max(0,byId[id].p?.hier_level||0));
    (levelBuckets[lv]||(levelBuckets[lv]=[])).push(id);
    if(topId) out.push(id);
    // 以「顶级子类目」为分区单位，嵌套子类目及其后代一并归入同一扇区，杜绝漏铺
    if(topSubId){ (descBySub[topSubId]||(descBySub[topSubId]=[])).push(id); }
    (children[id]||[]).forEach(k=>{
      if(!byId[k]) return;
      const isSub=byId[k].t==='SubCategory';
      if(isSub && topId && !topSubId){ (subsByTop[topId]||(subsByTop[topId]=[])).push(k); }
      walk(k, topId||(byId[k].t==='TopCategory'?k:null), topSubId||(isSub?k:null), out);
    });
  }
  tops.forEach(t=>{
    descByTop[t.id]=[];
    walk(t.id,t.id,null,descByTop[t.id]);
  });
  // 视角与根节点单独补入层级桶（视角不在「层级」树内）
  (info.perspectives||[]).forEach(p=>{
    if(byId[p.id] && !seen.has(p.id)){ seen.add(p.id); levelBuckets[1].push(p.id); }
  });
  const rid=info.rootId;
  if(rid && byId[rid] && !seen.has(rid)){ seen.add(rid); levelBuckets[0].push(rid); }
  ids.forEach(id=>{ if(!seen.has(id)){ seen.add(id); levelBuckets[5].push(id); } });
  const weights=tops.map(t=>Math.max(1,count[t.id]||1));
  const wsum=weights.reduce((a,b)=>a+b,0)||1;
  return {byId,ids,tops,children,count,subsByTop,descByTop,descBySub,levelBuckets,weights,wsum,rootId:rid};
}
// 按面积均匀填充环形扇区 [a0,a1] × [r0,r1]
function fillWedge(pos, ids, cx,cy,a0,a1,r0,r1,phase){
  const n=ids.length; if(!n) return;
  const r02=r0*r0, r12=r1*r1, span=a1-a0, ph=phase||0;
  for(let i=0;i<n;i++){
    const r=Math.sqrt(r02+((i+0.5)/n)*(r12-r02));
    const a=a0+span*vdc(i+1+ph);
    pos[ids[i]]={x:cx+Math.cos(a)*r,y:cy+Math.sin(a)*r};
  }
}
// 按面积均匀填充矩形（行列数按长宽比自适应）
function fillRect(pos, ids, x,y,w,h,pad){
  const n=ids.length; if(!n) return;
  pad=pad==null?0:pad;
  const aw=Math.max(w-pad*2,10), ah=Math.max(h-pad*2,10);
  const cols=Math.max(1,Math.min(n,Math.ceil(Math.sqrt(n*aw/ah))));
  const rows=Math.ceil(n/cols);
  const cw=aw/cols, ch=ah/rows;
  for(let i=0;i<n;i++){
    const c=i%cols, r=(i/cols)|0;
    pos[ids[i]]={x:x+pad+(c+0.5)*cw, y:y+pad+(r+0.5)*ch};
  }
}
// 按面积均匀填充梯形带（金字塔 / 漏斗）
function fillBand(pos, ids, centerX, y0,y1,wTop,wBot){
  const n=ids.length; if(!n) return;
  // 每行宽度随 y 线性变化，行高按「该行可容纳面积」均匀切分
  const H=Math.abs(y1-y0)||1, sign=y1>=y0?1:-1;
  const rows=Math.max(1,Math.ceil(Math.sqrt(n*H/((wTop+wBot)/2)*1.2)));
  const hs=[];
  let tot=0;
  for(let r=0;r<rows;r++){
    const w0=wTop+(wBot-wTop)*(r/rows), w1=wTop+(wBot-wTop)*((r+1)/rows);
    const a=(w0+w1)/2*(H/rows); hs.push(a); tot+=a;
  }
  let cum=0;
  for(let r=0;r<rows;r++){
    const t=(r+0.5)/rows, w=wTop+(wBot-wTop)*t, rh=H/rows;
    const lo=Math.round(n*cum/tot);
    cum+=hs[r];
    const hi=r===rows-1?n:Math.min(n,Math.round(n*cum/tot));
    const cnt=Math.max(0,hi-lo);
    for(let j=0;j<cnt;j++){
      const id=ids[lo+j]; if(!id) continue;
      pos[id]={x:centerX-w/2+(j+0.5)/cnt*w, y:y0+sign*(r+0.5)*rh};
    }
  }
  // 兜底（四舍五入误差）
  ids.forEach((id,i)=>{ if(!pos[id]) pos[id]={x:0,y:y0+sign*(i/n)*H}; });
}
// 递归二分矩形树图：面积严格正比于子树节点数
function treemap(items, weights, W, H){
  const rects=[];
  function split(list, x,y,w,h){
    if(!list.length) return;
    if(list.length===1){ rects.push({id:list[0].id,x,y,w,h}); return; }
    const tot=list.reduce((s,it)=>s+it.w,0)||1;
    let acc=0, mid=0;
    for(;mid<list.length-1;mid++){
      acc+=list[mid].w;
      if(acc>=tot/2) break;
    }
    const left=list.slice(0,mid+1), right=list.slice(mid+1);
    const wl=left.reduce((s,it)=>s+it.w,0);
    const frac=Math.max(.08,Math.min(.92,wl/tot));
    if(w>=h){
      const w1=w*frac;
      split(left,x,y,w1,h); split(right,x+w1,y,w-w1,h);
    }else{
      const h1=h*frac;
      split(left,x,y,w,h1); split(right,x,y+h1,w,h-h1);
    }
  }
  split(items.map((id,i)=>({id,w:weights[i]||1})), -W/2,-H/2,W,H);
  return rects;
}
function weightedOrder(ctx){
  return ctx.tops.map((t,i)=>({id:t.id,w:ctx.weights[i]})).sort((a,b)=>b.w-a.w);
}
function radialCore(ctx, opts){
  const pos={}, byId=ctx.byId, cx=0, cy=0;
  const R=opts.R||RAD, R1=R*(opts.r1||.18), R2=R*(opts.r2||.32), R0=R*(opts.r0||.36);
  if(ctx.rootId) pos[ctx.rootId]={x:cx,y:cy};
  const weights=ctx.weights.map(w=>opts.equal?1:w), tot=weights.reduce((a,b)=>a+b,0)||1;
  let ang=-Math.PI/2;
  ctx.tops.forEach((t,i)=>{
    const span=TAU*weights[i]/tot, mid=ang+span/2;
    pos[t.id]={x:cx+Math.cos(mid)*R1,y:cy+Math.sin(mid)*R1};
    const subs=ctx.subsByTop[t.id]||[];
    const sw=subs.map(s=>opts.equal?1:Math.max(1,ctx.count[s]||1));
    const stot=sw.reduce((a,b)=>a+b,0)||1;
    let sa=ang;
    subs.forEach((s,j)=>{
      const sspan=span*sw[j]/stot, smid=sa+sspan/2;
      pos[s]={x:cx+Math.cos(smid)*R2,y:cy+Math.sin(smid)*R2};
      const desc=(ctx.descBySub[s]||[]).filter(id=>id!==s);
      fillWedge(pos,desc,cx,cy,sa,sa+sspan,R0,R,(i*7+j*3)%97);
      sa+=sspan;
    });
    // 无子类目的顶层大类，其后代直接铺满该扇区
    if(!subs.length) fillWedge(pos,(ctx.descByTop[t.id]||[]).filter(id=>id!==t.id),cx,cy,ang,ang+span,R0,R,i*11);
    ang+=span;
  });
  // 部门视角沿内环均匀分布，始终可见可点
  (opts.perspectives||[]).forEach((p,i)=>{
    const a=-Math.PI/2+i*TAU/Math.max(1,opts.perspectives.length);
    pos[p.id]={x:Math.cos(a)*R*0.075,y:Math.sin(a)*R*0.075};
  });
  return pos;
}
function layeredTree(ctx, opts){
  const pos={}, colW=opts.colW, rowH=opts.rowH;
  const N=ctx.ids.length;
  const maxCols=opts.maxCols||Math.max(40,Math.ceil(Math.sqrt(N*1.35)));
  let y=-(Math.ceil(N/maxCols)*rowH)/2;
  for(let lv=0;lv<=5;lv++){
    const arr=ctx.levelBuckets[lv]||[];
    if(!arr.length) continue;
    const rows=Math.ceil(arr.length/maxCols);
    const cols=Math.min(maxCols,arr.length);
    for(let r=0;r<rows;r++){
      const slice=arr.slice(r*maxCols,(r+1)*maxCols);
      const w=slice.length*colW;
      slice.forEach((id,j)=>{ pos[id]={x:-w/2+(j+0.5)*colW, y:y+(r+0.5)*rowH}; });
    }
    y+=rows*rowH+opts.gap;
  }
  let minY=1e9,maxY=-1e9;
  Object.keys(pos).forEach(id=>{ minY=Math.min(minY,pos[id].y); maxY=Math.max(maxY,pos[id].y); });
  const off=(minY+maxY)/2;
  Object.keys(pos).forEach(id=>{ pos[id].y-=off; });
  return pos;
}
function fillMissing(pos, ctx, W, H){
  const left=ctx.ids.filter(id=>!pos[id]||!Number.isFinite(pos[id].x)||!Number.isFinite(pos[id].y));
  if(left.length) fillRect(pos,left,-W/2,-H/2,W,H,20);
  return pos;
}

function compute(mode, info){
  const ctx=context(info);
  const pers=info.perspectives||[];
  const opts={perspectives:pers};
  let pos={};

  if(mode==='dynamic'||mode==='sunburst'||mode==='onion'){
    pos=radialCore(ctx, Object.assign({},opts,{
      equal:mode==='onion',
      r1:mode==='dynamic'?.18:.18, r2:mode==='dynamic'?.32:.32, r0:mode==='dynamic'?.36:.36
    }));
    return fillMissing(pos,ctx,RAD*2,RAD*2);
  }

  if(mode==='tree'||mode==='org'){
    pos=layeredTree(ctx, mode==='org'
      ? {colW:28,rowH:36,gap:44}
      : {colW:24,rowH:30,gap:36});
    return fillMissing(pos,ctx,BOX_W,BOX_H);
  }

  if(mode==='mindmap'){
    // 左右双翼：按子树规模分配纵向带高，密度处处均匀
    const items=weightedOrder(ctx), tot=ctx.wsum||1;
    const H=BOX_H*1.1, X1=520, X2=900, X3=BOX_W/2;
    let y=-H/2;
    if(ctx.rootId) pos[ctx.rootId]={x:0,y:0};
    items.forEach((it,i)=>{
      const h=H*it.w/tot, sign=i%2===0?1:-1, mid=y+h/2;
      pos[it.id]={x:sign*X1,y:mid};
      const desc=(ctx.descByTop[it.id]||[]).filter(id=>id!==it.id);
      const x0=sign>0?X2:-X3, w=X3-X2;
      fillRect(pos,desc,x0,y,w,h,12);
      y+=h;
    });
    pers.forEach((p,i)=>{ pos[p.id]={x:0,y:-H/2+(i+.5)*H/Math.max(pers.length,1)}; });
    return fillMissing(pos,ctx,BOX_W,H);
  }

  if(mode==='fishbone'){
    // 鱼骨：鱼头在右，13 根主刺按子树规模切分脊柱，后代铺在上下刺带内
    const spine=BOX_W*0.94, headX=spine*0.52, tailX=-spine*0.48;
    const items=weightedOrder(ctx), tot=ctx.wsum||1;
    if(ctx.rootId) pos[ctx.rootId]={x:headX,y:FISH_Y};
    let x=headX-260;
    items.forEach((it,i)=>{
      const seg=(headX-260-tailX)*it.w/tot, sign=i%2===0?-1:1;
      const cx=x-seg/2, bandH=Math.max(160,seg*0.85);
      pos[it.id]={x:cx,y:FISH_Y+sign*120};
      const desc=(ctx.descByTop[it.id]||[]).filter(id=>id!==it.id);
      fillBand(pos,desc,cx,FISH_Y+sign*120,FISH_Y+sign*(120+bandH),seg*0.94,seg*0.94);
      x-=seg;
    });
    pers.forEach((p,i)=>{ pos[p.id]={x:headX+180+Math.floor(i/5)*120,y:FISH_Y+(i%5-2)*110}; });
    return fillMissing(pos,ctx,BOX_W,BOX_H);
  }

  if(mode==='bracket'||mode==='nested'){
    // 矩形树图分区：每个大类占一块与其节点数成正比的区域
    const items=weightedOrder(ctx), rects=treemap(items.map(it=>it.id),items.map(it=>it.w),BOX_W,BOX_H);
    if(ctx.rootId) pos[ctx.rootId]={x:0,y:0};
    rects.forEach((rc,i)=>{
      const desc=(ctx.descByTop[rc.id]||[]).filter(id=>id!==rc.id);
      if(mode==='bracket'){
        pos[rc.id]={x:rc.x+130,y:rc.y+rc.h/2};
        fillRect(pos,desc,rc.x+250,rc.y+10,Math.max(40,rc.w-260),Math.max(40,rc.h-20),6);
      }else{
        pos[rc.id]={x:rc.x+Math.min(130,rc.w/3),y:rc.y+Math.min(90,rc.h/3)};
        fillRect(pos,desc,rc.x+8,rc.y+8,Math.max(20,rc.w-16),Math.max(20,rc.h-16),4);
      }
    });
    pers.forEach((p,i)=>{
      const a=-Math.PI/2+i*TAU/Math.max(pers.length,1);
      pos[p.id]={x:Math.cos(a)*320,y:Math.sin(a)*240};
    });
    return fillMissing(pos,ctx,BOX_W,BOX_H);
  }

  if(mode==='pyramid'||mode==='funnel'){
    // 金字塔：上尖下宽；漏斗：上宽下窄，按大类规模分层均匀填充
    const W=BOX_W*0.96, H=BOX_H*1.05;
    const items=weightedOrder(ctx), tot=ctx.wsum||1;
    let y=-H/2;
    if(ctx.rootId) pos[ctx.rootId]={x:0,y:y-140};
    items.forEach((it,i)=>{
      const h=H*it.w/tot;
      const t0=(y+H/2)/H, t1=(y+h+H/2)/H;
      const w0=mode==='pyramid'?W*t0:W*(1-t0*0.82);
      const w1=mode==='pyramid'?W*t1:W*(1-t1*0.82);
      pos[it.id]={x:0,y:y+h/2};
      const desc=(ctx.descByTop[it.id]||[]).filter(id=>id!==it.id);
      const xoff=mode==='pyramid'?-W*0.36:-W*0.42;
      fillBand(pos,desc,0,y,y+h,Math.max(60,w0*0.44),Math.max(60,w1*0.44));
      // 大类相对带中心向右/左错开，与后代区域区分
      pos[it.id].x=(mode==='pyramid'?1:-1)*Math.max(40,Math.min(w0,w1)*0.36);
      y+=h;
    });
    pers.forEach((p,i)=>{ pos[p.id]={x:(i%5-2)*180,y:-H/2-260+Math.floor(i/5)*130}; });
    return fillMissing(pos,ctx,W,H+400);
  }

  return fillMissing(pos,ctx,RAD*2,RAD*2);
}

function drawGuides(mode, info, ctx){
  const U=RAD;
  ctx.save();
  ctx.strokeStyle=info.stroke||'rgba(217,167,88,.45)'; ctx.lineWidth=1.4;
  if(mode==='fishbone'){
    const spine=BOX_W*0.94, headX=spine*0.52, tailX=-spine*0.48, cy=FISH_Y;
    ctx.beginPath(); ctx.moveTo(tailX,cy); ctx.lineTo(headX,cy);
    ctx.lineTo(headX-U*0.07,cy-U*0.034); ctx.moveTo(headX,cy); ctx.lineTo(headX-U*0.07,cy+U*0.034);
    for(let i=0;i<13;i++){
      const rx=headX-260-(i+0.5)*(headX-260-tailX)/13, sy=i%2===0?-1:1;
      ctx.beginPath(); ctx.moveTo(rx,cy); ctx.lineTo(rx,sy*(Math.min(1200,260+i*70))+cy); ctx.stroke();
    }
  }else if(mode==='sunburst'||mode==='onion'||mode==='dynamic'){
    [U*.18,U*.32,U*.36,U*.68,U*1.0].forEach(r=>{ ctx.beginPath(); ctx.arc(0,0,r,0,TAU); ctx.stroke(); });
  }else if(mode==='nested'){
    [1,.82,.64].forEach(s=>{
      const w=BOX_W*s,h=BOX_H*s,r=14;
      ctx.beginPath(); ctx.roundRect(-w/2,-h/2,w,h,r); ctx.stroke();
    });
  }else if(mode==='pyramid'){
    const W=BOX_W*0.96,H=BOX_H*1.05;
    ctx.beginPath(); ctx.moveTo(0,-H/2-140); ctx.lineTo(W/2,H/2); ctx.lineTo(-W/2,H/2); ctx.closePath(); ctx.stroke();
  }else if(mode==='funnel'){
    const W=BOX_W*0.96,H=BOX_H*1.05;
    ctx.beginPath(); ctx.moveTo(-W/2,-H/2); ctx.lineTo(W/2,-H/2);
    ctx.lineTo(W*0.09,H/2); ctx.lineTo(-W*0.09,H/2); ctx.closePath(); ctx.stroke();
  }else if(mode==='bracket'){
    const n=Math.max((info.TOP_CATS||[]).length,1), step=BOX_H/n;
    const y0=-BOX_H/2, y1=BOX_H/2;
    [-BOX_W/2+14,-BOX_W/2+240].forEach(x=>{
      ctx.beginPath(); ctx.moveTo(x+14,y0); ctx.quadraticCurveTo(x-8,y0,x-8,(y0+y1)/2);
      ctx.quadraticCurveTo(x-8,y1,x+14,y1); ctx.stroke();
    });
  }else if(mode==='tree'||mode==='org'){
    ctx.setLineDash([6,8]);
    for(let i=0;i<=5;i++){
      const y=-BOX_H/2+i*(BOX_H/5);
      ctx.beginPath(); ctx.moveTo(-BOX_W/2,y); ctx.lineTo(BOX_W/2,y); ctx.stroke();
    }
    ctx.setLineDash([]);
  }
  ctx.restore();
}

window.GraphLayouts={compute,drawGuides,vdc};
})();
