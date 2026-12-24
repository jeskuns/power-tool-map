/* 电动工具知识图谱 — 全景总览多形态布局（零依赖）
 * 所有形态共用同一棵「层级」树（13 大类 → 82 子类目 → 实体），仅改变坐标与辅助线。
 * window.GraphLayouts.compute(mode, info) → { [id]: {x,y} }
 * window.GraphLayouts.drawGuides(mode, info, ctx) → 在节点/边之前绘制轮廓辅助线
 */
(function(){
'use strict';
const TAU=Math.PI*2;

function levels(info){
  const buckets={0:[],1:[],2:[],3:[],4:[]};
  info.ids.forEach(id=>{
    const n=info.byId[id]; if(!n) return;
    const lv=Math.min(4,Math.max(0,n.p?.hier_level||0));
    buckets[lv].push(id);
  });
  Object.values(buckets).forEach(a=>a.sort((a,b)=>info.byId[a].n.localeCompare(info.byId[b].n,'zh')));
  return buckets;
}
// 按 13 大类顺序排列子类目，保证同属一个大类的子类目相邻
function orderedSubs(info){
  const order=new Map(info.TOP_CATS.map((t,i)=>[t.n,i]));
  const tops=info.TOP_CATS.map(t=>t.id).filter(id=>info.visible.has(id));
  const subs={};
  tops.forEach(t=>subs[t]=[]);
  info.ids.forEach(id=>{
    const n=info.byId[id]; if(!n) return;
    if(n.t==='SubCategory'){
      const top=info.parentOf(id)||'';
      if(subs[top]) subs[top].push(id);
    }
  });
  Object.values(subs).forEach(a=>a.sort((a,b)=>info.byId[a].n.localeCompare(info.byId[b].n,'zh')));
  return {tops,subs};
}
function childrenOfVisible(info,id){
  return (info.treeChildren[id]||[]).filter(k=>info.visible.has(k));
}

function compute(mode, info){
  const L=levels(info), rid=info.rootId;
  const {tops,subs}=orderedSubs(info);
  const S=info.size, cx=0, cy=0; // 坐标系以画布中心为原点（app.js 的 tx/ty 会居中）
  const pos={};
  const set=(id,x,y)=>{ pos[id]={x,y}; };
  const unit=Math.min(S.w,S.h);

  if(mode==='tree'||mode==='org'){
    // 自上而下层次树：先算每个可见节点的叶子宽度
    const lw={};
    function measure(id,seen){
      if(lw[id]!=null) return lw[id];
      if(seen.has(id)) return 1; seen.add(id);
      const kids=childrenOfVisible(info,id);
      lw[id]=kids.length?kids.reduce((s,k)=>s+measure(k,new Set(seen)),0):1;
      return lw[id];
    }
    if(rid) measure(rid,new Set());
    const colW=mode==='org'?150:120, rowH=mode==='org'?180:165;
    let cursor=0;
    function place(id,depth,seen){
      if(pos[id]||seen.has(id)) return; seen.add(id);
      const kids=childrenOfVisible(info,id);
      const w=lw[id]||1;
      if(!kids.length){
        set(id,(cursor+w/2)*colW,depth*rowH);
      }else{
        let start=cursor;
        kids.forEach(k=>place(k,depth+1,new Set(seen)));
        const xs=kids.map(k=>pos[k].x);
        set(id,(Math.min(...xs)+Math.max(...xs))/2,depth*rowH);
      }
      cursor+=w;
    }
    if(rid) place(rid,0,new Set());
    // 平移到中心
    const all=Object.values(pos), minX=Math.min(...all.map(p=>p.x)), maxX=Math.max(...all.map(p=>p.x));
    const midX=(minX+maxX)/2, midY=(0+(Math.max(...all.map(p=>p.y))))/2;
    Object.keys(pos).forEach(id=>{ pos[id].x-=midX; pos[id].y-=midY; });
    return pos;
  }

  if(mode==='mindmap'){
    if(rid) set(rid,0,0);
    const right=tops.filter((_,i)=>i%2===0), left=tops.filter((_,i)=>i%2===1);
    const placeSide=(arr,sign)=>{
      const n=arr.length||1, step=unit*0.20;
      arr.forEach((t,i)=>{
        const y=(i-(n-1)/2)*step;
        set(t,sign*unit*0.24,y);
        const ks=subs[t]||[];
        const kstep=Math.min(step/Math.max(ks.length,1),42);
        ks.forEach((k,j)=>set(k,sign*unit*0.46,y+(j-(ks.length-1)/2)*kstep));
      });
    };
    placeSide(right,1); placeSide(left,-1);
    info.ids.forEach(id=>{ if(!pos[id]) set(id,unit*0.62,(Math.random()-0.5)*unit*0.5); });
    return pos;
  }

  if(mode==='fishbone'){
    // 鱼头在右（根），13 大类为主刺上下交替，子类目为小刺
    const spine=unit*0.78, headX=spine*0.56;
    if(rid) set(rid,headX,0);
    tops.forEach((t,i)=>{
      const sign=i%2===0?-1:1;
      const x=headX-spine*0.14-(i+1)*(spine*0.75/Math.max(tops.length,1));
      const y=sign*unit*0.18;
      set(t,x,y);
      const ks=subs[t]||[];
      ks.forEach((k,j)=>{
        const kx=x-(j-(ks.length-1)/2)*26;
        set(k,kx,sign*(unit*0.18+34+j*12));
      });
    });
    info.ids.forEach(id=>{ if(!pos[id]) set(id,-spine*0.4,(Math.random()-0.5)*unit*0.4); });
    return pos;
  }

  if(mode==='bracket'){
    if(rid) set(rid,-unit*0.42,0);
    const n=tops.length||1, step=unit*0.075;
    tops.forEach((t,i)=>{
      const y=(i-(n-1)/2)*step;
      set(t,-unit*0.16,y);
      const ks=subs[t]||[];
      ks.forEach((k,j)=>set(k,unit*0.06+Math.floor(j/4)*unit*0.11,y+(j%4-1.5)*28));
    });
    info.ids.forEach(id=>{ if(!pos[id]) set(id,unit*0.42,(Math.random()-0.5)*unit*0.4); });
    return pos;
  }

  if(mode==='nested'){
    // 同心矩形：根最外 → 13 大类网格 → 子类目在各自大类框内
    if(rid) set(rid,0,0);
    const cols=4, rows=Math.ceil(tops.length/cols), cellW=unit*0.30, cellH=unit*0.24;
    tops.forEach((t,i)=>{
      const bx=(i%cols-(cols-1)/2)*cellW, by=(Math.floor(i/cols)-(rows-1)/2)*cellH;
      set(t,bx,by);
      const ks=subs[t]||[];
      ks.forEach((k,j)=>set(k,bx+(j%3-1)*cellW*0.26,by+(Math.floor(j/3)-0.5)*cellH*0.32));
    });
    info.ids.forEach(id=>{ if(!pos[id]) set(id,(Math.random()-0.5)*unit*0.7,(Math.random()-0.5)*unit*0.6); });
    return pos;
  }

  if(mode==='sunburst'||mode==='onion'){
    // 旭日：按后代节点数占比分配扇区；洋葱圈：等角扇区
    if(rid) set(rid,0,0);
    const R=unit*0.40;
    const weights=tops.map(t=>mode==='sunburst'?Math.max(3,Math.log1p(info.treeCount[t]||1)):1);
    const total=weights.reduce((a,b)=>a+b,0)||1;
    let ang=-Math.PI/2;
    tops.forEach((t,i)=>{
      const span=TAU*weights[i]/total;
      const mid=ang+span/2;
      set(t,Math.cos(mid)*R*0.52,Math.sin(mid)*R*0.52);
      const ks=subs[t]||[];
      ks.forEach((k,j)=>{
        const a=ang+span*(j+0.5)/Math.max(ks.length,1);
        set(k,Math.cos(a)*R*0.88,Math.sin(a)*R*0.88);
      });
      ang+=span;
    });
    info.ids.forEach(id=>{ if(!pos[id]) set(id,Math.cos(ang)*R,Math.sin(ang)*R); });
    return pos;
  }

  if(mode==='pyramid'||mode==='funnel'){
    // 金字塔：顶根→中大类→底子类目；漏斗：上宽下窄逐层收敛
    const W=unit*0.82, H=unit*0.64;
    const yTop=-H/2, yMid=0, yBot=H/2;
    if(rid) set(rid,0,yTop);
    const n=tops.length||1;
    tops.forEach((t,i)=>{
      const x=(i-(n-1)/2)*(W/Math.max(n,1));
      set(t,x,mode==='pyramid'?yMid:yMid-H*0.12);
      const ks=subs[t]||[];
      ks.forEach((k,j)=>{
        const kx=x+(j-(ks.length-1)/2)*20;
        set(k,kx,mode==='pyramid'?yBot+(j%2)*26:yBot-H*0.22+(j%2)*24);
      });
    });
    info.ids.forEach(id=>{ if(!pos[id]) set(id,(Math.random()-0.5)*W*0.5,yBot); });
    return pos;
  }

  return pos;
}

function drawGuides(mode, info, ctx){
  const U=Math.min(info.size.w,info.size.h), S=info.stroke;
  ctx.save();
  ctx.strokeStyle=S; ctx.lineWidth=1.4;
  if(mode==='fishbone'){
    const spine=U*0.78, headX=spine*0.56;
    ctx.beginPath(); ctx.moveTo(headX-spine,0); ctx.lineTo(headX,0);
    ctx.lineTo(headX-U*0.08,-U*0.045); ctx.moveTo(headX,0); ctx.lineTo(headX-U*0.08,U*0.045);
    ctx.stroke();
  }else if(mode==='sunburst'||mode==='onion'){
    const R=U*0.40;
    [R*0.28,R*0.70,R*0.98].forEach(r=>{ ctx.beginPath(); ctx.arc(0,0,r,0,TAU); ctx.stroke(); });
  }else if(mode==='nested'){
    const W=U*1.35,H=U*0.95;
    [1,0.82,0.64].forEach((s,i)=>{
      const w=W*s,h=H*s,r=14;
      ctx.beginPath(); ctx.roundRect(-w/2,-h/2,w,h,r); ctx.stroke();
    });
  }else if(mode==='pyramid'){
    const W=U*0.90,H=U*0.64;
    ctx.beginPath(); ctx.moveTo(0,-H/2); ctx.lineTo(W/2,H/2); ctx.lineTo(-W/2,H/2); ctx.closePath(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(-W*0.44,0); ctx.lineTo(W*0.44,0); ctx.stroke();
  }else if(mode==='funnel'){
    const W=U*0.90,H=U*0.64;
    ctx.beginPath();
    ctx.moveTo(-W/2,-H/2); ctx.lineTo(W/2,-H/2);
    ctx.lineTo(W*0.18,H/2); ctx.lineTo(-W*0.18,H/2); ctx.closePath(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(-W*0.36,-H*0.12); ctx.lineTo(W*0.36,-H*0.12); ctx.stroke();
  }else if(mode==='bracket'){
    const step=U*0.075, n=Math.max(info.TOP_CATS.length,1);
    const y0=-(n-1)/2*step, y1=(n-1)/2*step;
    [-U*0.29,U*0.0].forEach(x=>{
      ctx.beginPath(); ctx.moveTo(x+14,y0); ctx.quadraticCurveTo(x-8,y0,x-8,(y0+y1)/2);
      ctx.quadraticCurveTo(x-8,y1,x+14,y1); ctx.stroke();
    });
  }
  ctx.restore();
}

window.GraphLayouts={compute,drawGuides};
})();
