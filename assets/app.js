/* 电动工具知识图谱 — 零依赖 Canvas 力导向引擎 */
(function(){
'use strict';

// 类型配色 / 形状
const TYPE_STYLE = {
  Root:        {c:'#f59e0b', r:22, s:'star'},
  PartGroup:   {c:'#fb923c', r:14, s:'circle'},
  Part:        {c:'#f97316', r:11, s:'circle'},
  Function:    {c:'#22d3ee', r:13, s:'diamond'},
  Motion:      {c:'#67e8f9', r:9,  s:'circle'},
  Principle:   {c:'#a78bfa', r:11, s:'circle'},
  SafetyClass: {c:'#f472b6', r:10, s:'circle'},
  PowerSource: {c:'#4ade80', r:10, s:'circle'},
  UseDomain:   {c:'#2dd4bf', r:11, s:'circle'},
  Brand:       {c:'#38bdf8', r:14, s:'circle', img:true},
  Company:     {c:'#818cf8', r:11, s:'circle'},
  Category:    {c:'#facc15', r:12, s:'circle'},
  Model:       {c:'#60a5fa', r:7,  s:'circle', img:true},
  Standard:    {c:'#c084fc', r:9,  s:'circle'},
  TestItem:    {c:'#34d399', r:10, s:'circle'},
  TestCase:    {c:'#6ee7b7', r:8,  s:'circle'},
  FailureCase: {c:'#f87171', r:10, s:'circle'},
  Equipment:   {c:'#94a3b8', r:9,  s:'circle'},
  KnowledgePoint:{c:'#e879f9', r:7, s:'circle'},
  KPDomain:    {c:'#a21caf', r:10, s:'circle'},
  StdCatalog:  {c:'#c4b5fd', r:11, s:'diamond'},
  EqCategory:  {c:'#64748b', r:11, s:'diamond'}
};
const TYPE_LABEL = {
  Root:'根',PartGroup:'零部件系统',Part:'零部件',Function:'功能',Motion:'运动方式',
  Principle:'技术原理',SafetyClass:'防护等级',PowerSource:'动力源',UseDomain:'用途领域',
  Brand:'品牌',Company:'集团',Category:'品类',Model:'型号',Standard:'标准',
  TestItem:'测试项目',TestCase:'测试用例',FailureCase:'失效案例',Equipment:'设备',
  KnowledgePoint:'知识点',KPDomain:'知识点领域',StdCatalog:'标准分类',EqCategory:'设备类别'
};
const CORE_TYPES = ['Root','PartGroup','Part','Function','Motion','Principle',
  'SafetyClass','PowerSource','UseDomain','Category','Brand','Company','TestItem','KPDomain',
  'StdCatalog','EqCategory'];

let G = {nodes:[],edges:[]}, byId={}, adj={}, visible=new Set(), focusId=null;
let canvas, ctx, W, H, dpr=1;
let tx=0, ty=0, scale=1;
let nodeList=[], edgeList=[], imgCache={};
// 图片内嵌分片：路径索引 + 分片缓存
let imgIndex={}, shardCache={}, shardLoading={};
let hoverId=null, selectedId=null;
let dragNode=null, panning=false, lastX=0, lastY=0;
let raf=null, alpha=1;
const PREFETCH = 240; // 每节点最多展示的邻居数

// ---------- 初始化 ----------
async function init(){
  canvas = document.getElementById('graph');
  ctx = canvas.getContext('2d');
  resize();
  window.addEventListener('resize', resize);
  bindUI();
  // 图片路径索引与图谱数据并行加载（索引仅 0.8MB，不阻塞渲染）
  fetch('data/images/index.json?v=20261221b').then(r=>r.json()).then(m=>{imgIndex=m;}).catch(()=>{});
  try{
    const resp = await fetch('data/graph.json?v=20261222a');
    const total = +(resp.headers.get('Content-Length')||0);
    const ld = document.getElementById('loading');
    if(total && resp.body && resp.body.getReader){
      const reader = resp.body.getReader(); const chunks=[]; let got=0;
      while(true){
        const {done,value} = await reader.read();
        if(done) break;
        chunks.push(value); got+=value.length;
        ld.textContent = `正在加载图谱数据… ${Math.round(got/total*100)}%`;
      }
      const buf = new Uint8Array(got); let off=0;
      for(const c of chunks){ buf.set(c,off); off+=c.length; }
      G = JSON.parse(new TextDecoder('utf-8').decode(buf));
    }else{
      G = await resp.json();
    }
  }catch(e){
    document.getElementById('loading').textContent='数据加载失败：'+e.message;
    return;
  }
  indexGraph();
  document.getElementById('stat-nodes').textContent = G.meta.nodes.toLocaleString();
  document.getElementById('stat-edges').textContent = G.meta.edges.toLocaleString();
  document.getElementById('meta-info').textContent =
    `型号 ${G.meta.types.Model||0} · 标准 ${G.meta.types.Standard||0} · 知识点 ${G.meta.types.KnowledgePoint||0} · 零部件 ${G.meta.types.Part||0}`;
  buildTypeList();
  buildLegend();
  resetView();
  document.getElementById('loading').classList.add('hide');
}

function resize(){
  const wrap = document.getElementById('canvas-wrap');
  dpr = window.devicePixelRatio||1;
  W = wrap.clientWidth; H = wrap.clientHeight;
  canvas.width = W*dpr; canvas.height = H*dpr;
  canvas.style.width=W+'px'; canvas.style.height=H+'px';
  ctx.setTransform(dpr,0,0,dpr,0,0);
  draw();
}

function indexGraph(){
  byId={}; adj={};
  G.nodes.forEach(n=>{ byId[n.id]=n; adj[n.id]={in:[],out:[]}; n.x=undefined; n.y=undefined; n.vx=0; n.vy=0; });
  G.edges.forEach(e=>{
    if(adj[e.s]&&adj[e.t]){ adj[e.s].out.push(e); adj[e.t].in.push(e); }
  });
}

// ---------- 视图管理 ----------
function resetView(){
  visible = new Set();
  G.nodes.forEach(n=>{ if(CORE_TYPES.includes(n.t)) visible.add(n.id); });
  // 根 + 零部件系统 + 品类 + 品牌 优先，数量过多时按类型裁剪
  trimVisible();
  focusId = nidRoot();
  seedPositions();
  alpha = 1; kick();
  selectedId=null; document.getElementById('detail').classList.add('hidden');
}
function nidRoot(){ return G.nodes.find(n=>n.t==='Root')?.id || null; }

function trimVisible(){
  // 控制初始节点规模：品牌/品类/知识点领域过多时取有代表性的
  const caps = {Brand:40, Category:11, Company:20, KPDomain:15, TestItem:6};
  const cnt={};
  const keep=new Set();
  // 先保留非受限类型
  visible.forEach(id=>{
    const t=byId[id].t;
    if(!(t in caps)) keep.add(id);
  });
  // 受限类型按 say count/连接数排序取前 N
  Object.keys(caps).forEach(t=>{
    const ids=[...visible].filter(id=>byId[id].t===t);
    ids.sort((a,b)=>degree(b)-degree(a));
    ids.slice(0,caps[t]).forEach(id=>keep.add(id));
  });
  visible=keep;
}
function degree(id){ return (adj[id]?adj[id].in.length+adj[id].out.length:0); }

function seedPositions(){
  const cx=W/2, cy=H/2;
  visible.forEach(id=>{
    const n=byId[id];
    if(n.x===undefined){
      const a=Math.random()*Math.PI*2, r=40+Math.random()*200;
      n.x=cx+Math.cos(a)*r; n.y=cy+Math.sin(a)*r;
    }
    n.vx=0;n.vy=0;
  });
}

// 展开节点邻居
function expandNode(id, opts){
  opts=opts||{};
  const n=byId[id]; if(!n) return;
  const inc=[...(adj[id]?.in||[]),...(adj[id]?.out||[])];
  let added=0;
  for(const e of inc){
    const other = e.s===id?e.t:e.s;
    if(!visible.has(other) && added<PREFETCH){
      visible.add(other);
      const a=Math.random()*Math.PI*2;
      byId[other].x = n.x + Math.cos(a)*60;
      byId[other].y = n.y + Math.sin(a)*60;
      byId[other].vx=0; byId[other].vy=0;
      added++;
    }
  }
  if(added){ alpha=Math.max(alpha,.6); kick(); }
  if(opts.focus){ focusId=id; centerOn(id); }
  updateStat();
  return added;
}
function collapseNode(id){
  const inc=[...(adj[id]?.in||[]),...(adj[id]?.out||[])];
  let removed=0;
  for(const e of inc){
    const other=e.s===id?e.t:e.s;
    if(other!==id && visible.has(other) && !isPinned(other)){
      visible.delete(other); removed++;
    }
  }
  alpha=Math.max(alpha,.5); kick(); updateStat();
}
function isPinned(id){
  // 核心类型始终保留
  return CORE_TYPES.includes(byId[id]?.t);
}
function expandAll(){
  let added=0;
  [...visible].forEach(id=>{ const a=expandNode(id); if(a)added+=a; });
  if(!added) alert('当前可见节点的所有邻居都已展开');
}
function updateStat(){
  // 可选：显示当前可见数量
}

// ---------- 力导向模拟 ----------
function tick(){
  const ids=[...visible].filter(id=>byId[id]);
  const k = Math.sqrt((W*H)/Math.max(ids.length,1))*0.82;
  const REP = k*k*1.15;
  // 斥力（O(n²)，节点数控制在 300 内）
  for(let i=0;i<ids.length;i++){
    const a=byId[ids[i]];
    for(let j=i+1;j<ids.length;j++){
      const b=byId[ids[j]];
      let dx=a.x-b.x, dy=a.y-b.y;
      let d2=dx*dx+dy*dy;
      if(d2<1){d2=1;dx=Math.random()-.5;dy=Math.random()-.5;}
      const d=Math.sqrt(d2);
      const f=REP/d2;
      const fx=dx/d*f, fy=dy/d*f;
      a.vx+=fx;a.vy+=fy;b.vx-=fx;b.vy-=fy;
    }
  }
  // 引力（只连可见节点）
  G.edges.forEach(e=>{
    if(!visible.has(e.s)||!visible.has(e.t)) return;
    const a=byId[e.s],b=byId[e.t];
    if(!a||!b) return;
    const dx=b.x-a.x, dy=b.y-a.y, d=Math.sqrt(dx*dx+dy*dy)||1;
    const f=(d-k)*0.04;
    const fx=dx/d*f, fy=dy/d*f;
    a.vx+=fx;a.vy+=fy;b.vx-=fx;b.vy-=fy;
  });
  // 向心力
  const cx=W/2,cy=H/2;
  ids.forEach(id=>{ const n=byId[id]; n.vx+=(cx-n.x)*0.008; n.vy+=(cy-n.y)*0.008; });
  // 积分
  ids.forEach(id=>{
    const n=byId[id];
    if(dragNode===id){n.vx=0;n.vy=0;return;}
    n.vx*=0.82; n.vy*=0.82;
    n.x+=n.vx*alpha; n.y+=n.vy*alpha;
  });
  alpha*=0.985;
  if(alpha<0.02) alpha=0.02;
}
function kick(){ if(!raf) raf=requestAnimationFrame(loop); }
function loop(){ tick(); draw(); if(alpha>0.021 || dragNode || panning) raf=requestAnimationFrame(loop); else raf=null; }

// ---------- 绘制 ----------
function draw(){
  ctx.save();
  ctx.clearRect(0,0,W,H);
  ctx.translate(tx,ty); ctx.scale(scale,scale);
  // 边
  ctx.lineWidth=1/scale;
  G.edges.forEach(e=>{
    if(!visible.has(e.s)||!visible.has(e.t)) return;
    const a=byId[e.s],b=byId[e.t]; if(!a||!b||a.x===undefined||b.x===undefined) return;
    const hi = (hoverId&&(e.s===hoverId||e.t===hoverId)) || (selectedId&&(e.s===selectedId||e.t===selectedId));
    ctx.strokeStyle = hi? 'rgba(245,158,11,.85)' : 'rgba(120,140,170,.22)';
    ctx.lineWidth = (hi?1.8:0.8)/scale;
    ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke();
  });
  // 节点
  const ids=[...visible];
  for(const id of ids){
    const n=byId[id]; if(!n||n.x===undefined) continue;
    const st=TYPE_STYLE[n.t]||{c:'#888',r:8,s:'circle'};
    const active = id===selectedId||id===hoverId;
    const r=st.r*(id===focusId?1.3:1)*(active?1.15:1);
    // 图片节点（品牌 logo / 型号产品图）
    if(st.img && n.img && imgCache[id]){
      const isLogo = n.t==='Brand';
      ctx.save();
      ctx.shadowColor=st.c; ctx.shadowBlur=(active?14:6);
      ctx.fillStyle=isLogo?'#f4f7fc':'#0d1117';
      ctx.beginPath();ctx.arc(n.x,n.y,r+2,0,Math.PI*2);ctx.fill();
      ctx.shadowBlur=0;
      ctx.beginPath();ctx.arc(n.x,n.y,r+2,0,Math.PI*2);ctx.clip();
      const im=imgCache[id], iw=im.width||1, ih=im.height||1, ratio=iw/ih;
      if(!isLogo || (ratio>0.85 && ratio<1.18)){
        const side=Math.min(iw,ih), sx=(iw-side)/2, sy=(ih-side)/2;
        ctx.drawImage(im,sx,sy,side,side,n.x-r-1,n.y-r-1,(r+1)*2,(r+1)*2);
      }else{
        const pad=3, max=(r+1)*2-pad*2, sc2=Math.min(max/iw,max/ih);
        const w=iw*sc2,h=ih*sc2;
        ctx.drawImage(im,n.x-w/2,n.y-h/2,w,h);
      }
      ctx.restore();
      ctx.strokeStyle=st.c;ctx.lineWidth=(active?2:1.2)/scale;
      ctx.beginPath();ctx.arc(n.x,n.y,r+1,0,Math.PI*2);ctx.stroke();
    }else{
      drawShape(n.x,n.y,r,st,scale,active);
    }
    if(id===selectedId||id===hoverId){
      ctx.strokeStyle='rgba(255,255,255,.9)';ctx.lineWidth=1.6/scale;
      ctx.beginPath();ctx.arc(n.x,n.y,r+5,0,Math.PI*2);ctx.stroke();
      if(id===selectedId){ // 选中节点外圈脉冲
        ctx.strokeStyle=st.c;ctx.lineWidth=1/scale;ctx.globalAlpha=.5;
        ctx.beginPath();ctx.arc(n.x,n.y,r+9,0,Math.PI*2);ctx.stroke();ctx.globalAlpha=1;
      }
    }
    // 标签：重要节点 / 悬停 / 放大时显示，带胶囊底
    if(st.r>=9 || scale>1.3 || id===hoverId || id===selectedId){
      const full=n.n||'';
      const label = full.length>14 ? full.slice(0,13)+'…' : full;
      ctx.font = `${id===hoverId||id===selectedId?12:11}px "Microsoft YaHei",sans-serif`;
      ctx.textAlign='center';ctx.textBaseline='top';
      const tw=ctx.measureText(label).width;
      ctx.fillStyle = id===hoverId||id===selectedId ? 'rgba(13,17,23,.92)':'rgba(13,17,23,.7)';
      roundRect(ctx,n.x-tw/2-5,n.y+r+2,tw+10,16,5);ctx.fill();
      ctx.fillStyle = id===hoverId?'#fbbf24':'rgba(225,235,248,.9)';
      ctx.fillText(label, n.x, n.y+r+4);
    }
  }
  ctx.restore();
  document.getElementById('zoom-badge').textContent=Math.round(scale*100)+'%';
}
function roundRect(c,x,y,w,h,r){
  c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);
  c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath();
}
function drawShape(x,y,r,st,sc){
  // 发光 + 径向渐变，让节点有立体质感
  ctx.save();
  ctx.shadowColor=st.c; ctx.shadowBlur=(r>=10?12:6);
  const g=ctx.createRadialGradient(x-r*0.35,y-r*0.4,r*0.1,x,y,r);
  g.addColorStop(0,'#ffffff'); g.addColorStop(0.25,st.c); g.addColorStop(1,shade(st.c,-0.35));
  ctx.fillStyle=g; ctx.strokeStyle='rgba(255,255,255,.55)'; ctx.lineWidth=1.2/sc;
  if(st.s==='diamond'){
    ctx.beginPath();ctx.moveTo(x,y-r);ctx.lineTo(x+r,y);ctx.lineTo(x,y+r);ctx.lineTo(x-r,y);ctx.closePath();
  }else if(st.s==='star'){
    ctx.beginPath();
    for(let i=0;i<10;i++){ const a=i*Math.PI/5-Math.PI/2, rr=i%2?r*0.45:r;
      const px=x+Math.cos(a)*rr,py=y+Math.sin(a)*rr; i?ctx.lineTo(px,py):ctx.moveTo(px,py); }
    ctx.closePath();
  }else{
    ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);
  }
  ctx.fill(); ctx.shadowBlur=0; ctx.stroke();
  // 内高光
  ctx.beginPath();ctx.arc(x-r*0.3,y-r*0.35,Math.max(r*0.18,1),0,Math.PI*2);
  ctx.fillStyle='rgba(255,255,255,.55)';ctx.fill();
  ctx.restore();
}
// 颜色明暗调整
function shade(hex,amt){
  const n=parseInt(hex.slice(1),16);
  let r=(n>>16)&255,g=(n>>8)&255,b=n&255;
  const f=x=>Math.max(0,Math.min(255,Math.round(x+(amt>0?(255-x)*amt:x*amt))));
  return '#'+[f(r),f(g),f(b)].map(v=>v.toString(16).padStart(2,'0')).join('');
}
// 按需取图片 dataURI：命中分片则返回；未加载则触发分片 fetch 并返回 null（下次重试）
function getImgSrc(path){
  const meta = imgIndex[path];
  if(!meta) return path;                    // 索引外（兼容旧路径/无内嵌图）直接回退
  const shard = meta[0];
  if(shardCache[shard]) return shardCache[shard][path] || null;
  if(!shardLoading[shard]){
    shardLoading[shard]=true;
    const shardFile = 'shard_'+String(shard).padStart(2,'0')+'.json?v=20261221b';
    fetch('data/images/'+shardFile)
      .then(r=>r.json()).then(m=>{shardCache[shard]=m;kick();})
      .catch(()=>{shardCache[shard]={};}).finally(()=>{delete shardLoading[shard];});
  }
  return null;
}
function loadImages(){
  visible.forEach(id=>{
    const n=byId[id];
    if(n?.img && !imgCache[id] && !imgCache['err_'+id]){
      const src=getImgSrc(n.img);
      if(!src) return;                      // 分片尚未就绪，下个周期再试
      const im=new Image();
      im.onload=()=>{imgCache[id]=im;kick();};
      im.onerror=()=>{imgCache['err_'+id]=true;};
      im.src=src;
    }
  });
}
setInterval(loadImages,600);

// ---------- 坐标变换 ----------
function screenToWorld(sx,sy){ return {x:(sx-tx)/scale, y:(sy-ty)/scale}; }
function centerOn(id){
  const n=byId[id]; if(!n||n.x===undefined)return;
  tx=W/2-n.x*scale; ty=H/2-n.y*scale; kick();
}
function fitView(){
  const ids=[...visible].filter(id=>byId[id]?.x!==undefined);
  if(!ids.length)return;
  let minx=1e9,miny=1e9,maxx=-1e9,maxy=-1e9;
  ids.forEach(id=>{const n=byId[id];minx=Math.min(minx,n.x);maxx=Math.max(maxx,n.x);
    miny=Math.min(miny,n.y);maxy=Math.max(maxy,n.y);});
  const w=maxx-minx||1,h=maxy-miny||1;
  scale=Math.min((W-120)/w,(H-120)/h,2.2); scale=Math.max(scale,.15);
  tx=W/2-(minx+maxx)/2*scale; ty=H/2-(miny+maxy)/2*scale; kick();
}
function zoomAt(factor,sx,sy){
  const old=scale; scale=Math.max(.1,Math.min(5,scale*factor));
  tx=sx-(sx-tx)*(scale/old); ty=sy-(sy-ty)*(scale/old); kick();
}

// ---------- 交互 ----------
function hitTest(sx,sy){
  const p=screenToWorld(sx,sy);
  let best=null,bd=1e9;
  for(const id of visible){
    const n=byId[id]; if(!n||n.x===undefined)continue;
    const r=(TYPE_STYLE[n.t]?.r||8)+6;
    const d=(n.x-p.x)**2+(n.y-p.y)**2;
    if(d<r*r && d<bd){bd=d;best=id;}
  }
  return best;
}
function bindUI(){
  const c=canvas;
  c.addEventListener('mousedown',e=>{
    const r=c.getBoundingClientRect(), sx=e.clientX-r.left, sy=e.clientY-r.top;
    const id=hitTest(sx,sy);
    if(id && e.button===0){ dragNode=id; byId[id].fx=true; }
    else { panning=true; }
    lastX=e.clientX;lastY=e.clientY; kick();
  });
  window.addEventListener('mousemove',e=>{
    const r=c.getBoundingClientRect(), sx=e.clientX-r.left, sy=e.clientY-r.top;
    if(dragNode){
      const p=screenToWorld(sx,sy); byId[dragNode].x=p.x; byId[dragNode].y=p.y;
      kick();
    }else if(panning){
      tx+=e.clientX-lastX; ty+=e.clientY-lastY; lastX=e.clientX;lastY=e.clientY; kick();
    }else{
      const id=hitTest(sx,sy);
      if(id!==hoverId){hoverId=id;kick();}
      c.style.cursor=id?'pointer':'grab';
    }
  });
  window.addEventListener('mouseup',()=>{ if(dragNode){byId[dragNode].fx=false;dragNode=null;} panning=false; });
  c.addEventListener('wheel',e=>{e.preventDefault();
    const r=c.getBoundingClientRect();
    zoomAt(e.deltaY<0?1.12:1/1.12, e.clientX-r.left, e.clientY-r.top);
  },{passive:false});
  c.addEventListener('click',e=>{
    const r=c.getBoundingClientRect(), sx=e.clientX-r.left, sy=e.clientY-r.top;
    const id=hitTest(sx,sy);
    if(id) select(id);
  });
  c.addEventListener('dblclick',e=>{
    const r=c.getBoundingClientRect(), sx=e.clientX-r.left, sy=e.clientY-r.top;
    const id=hitTest(sx,sy);
    if(id){ expandNode(id,{focus:true}); select(id); }
  });
  c.addEventListener('contextmenu',e=>{e.preventDefault();
    const r=c.getBoundingClientRect(); const id=hitTest(e.clientX-r.left,e.clientY-r.top);
    if(id) collapseNode(id);
  });

  document.getElementById('btn-reset').onclick=resetView;
  document.getElementById('btn-expand-all').onclick=expandAll;
  document.getElementById('btn-fit').onclick=fitView;
  document.getElementById('zin').onclick=()=>zoomAt(1.2,W/2,H/2);
  document.getElementById('zout').onclick=()=>zoomAt(1/1.2,W/2,H/2);
  document.getElementById('zfit').onclick=fitView;
  document.getElementById('detail-close').onclick=()=>{
    document.getElementById('detail').classList.add('hidden');selectedId=null;kick();
  };
  document.getElementById('detail-focus').onclick=()=>{ if(selectedId){expandNode(selectedId,{focus:true});} };
  bindSearch();
}

// ---------- 搜索 ----------
function bindSearch(){
  const inp=document.getElementById('search'), drop=document.getElementById('search-drop');
  let timer=null;
  inp.addEventListener('input',()=>{
    clearTimeout(timer);
    const q=inp.value.trim().toLowerCase();
    if(!q){drop.classList.remove('show');drop.innerHTML='';return;}
    timer=setTimeout(()=>{
      const hits=G.nodes.filter(n=>n.n && n.n.toLowerCase().includes(q)).slice(0,40);
      if(!hits.length){drop.innerHTML='<div class="sd-empty">没有匹配节点</div>';}
      else{
        drop.innerHTML=hits.map(n=>
          `<div class="sd-item" data-id="${n.id}"><span class="sd-t">${TYPE_LABEL[n.t]||n.t}</span>`+
          `<span class="sd-n">${esc(n.n)}</span><span class="sd-c">${esc((n.c||'').slice(0,12))}</span></div>`).join('');
        drop.querySelectorAll('.sd-item').forEach(el=>{
          el.onclick=()=>{ jumpTo(el.dataset.id); drop.classList.remove('show'); inp.value=''; };
        });
      }
      drop.classList.add('show');
    },180);
  });
  inp.addEventListener('blur',()=>setTimeout(()=>drop.classList.remove('show'),200));
}
function jumpTo(id){
  if(!visible.has(id)){ expandNode(id); }
  // 把该节点的直接邻居也加进来，便于理解
  expandNode(id);
  select(id); focusId=id; centerOn(id); kick();
}
function esc(s){return String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}

// ---------- 属性面板 ----------
function select(id){
  selectedId=id; kick();
  const n=byId[id]; if(!n)return;
  const d=document.getElementById('detail');
  d.classList.remove('hidden');
  document.getElementById('detail-type').textContent=TYPE_LABEL[n.t]||n.t;
  document.getElementById('detail-name').textContent=n.n||'';
  const imgBox=document.getElementById('detail-img');
  if(n.img){
    const fillImg=()=>{ const src=getImgSrc(n.img); if(src) imgBox.innerHTML=`<img src="${src}" onerror="this.parentNode.style.display='none'">`; };
    fillImg();
    if(!imgBox.innerHTML){ // 分片未就绪，短暂轮询等待
      imgBox.style.display='none';
      let tries=0; const t=setInterval(()=>{ fillImg(); if(imgBox.innerHTML||++tries>40){clearInterval(t);} },250);
    }else imgBox.style.display='block';
  }else{imgBox.innerHTML='';imgBox.style.display='none';}
  document.getElementById('detail-desc').textContent=n.d||'';
  // 属性
  const props=Object.entries(n.p||{}).filter(([k,v])=>v!==''&&v!=null&&v!==0);
  document.getElementById('detail-props').innerHTML = props.length
    ? props.map(([k,v])=>`<div class="prop-row"><span class="prop-k">${esc(propLabel(k))}</span><span class="prop-v">${esc(String(v).slice(0,120))}</span></div>`).join('')
    : '<div class="prop-row"><span class="prop-k">（无更多属性）</span></div>';
  // 关系
  const inc=[...(adj[id]?.in||[]),...(adj[id]?.out||[])];
  document.getElementById('rel-count').textContent=`共 ${inc.length} 条`;
  const rels=inc.slice(0,60).map(e=>{
    const other=e.s===id?e.t:e.s, on=byId[other];
    const arrow=e.s===id?'→':'←';
    return `<div class="rel-item" data-id="${other}">${esc(TYPE_LABEL[on?.t]||'?')} ${arrow} <span class="rr">${esc(e.r)}</span> ${esc(on?.n||'')}</div>`;
  }).join('');
  document.getElementById('detail-rels').innerHTML=rels||'<div class="sd-empty">无关系</div>';
  document.querySelectorAll('#detail-rels .rel-item').forEach(el=>{
    el.onclick=()=>jumpTo(el.dataset.id);
  });
}
function propLabel(k){
  const m={b:'品牌',be:'品牌英文',t:'类型',c:'品类',c1:'大类',p:'动力',m:'型号',id:'编号',n:'名称',
    v:'电压',w:'功率',tq:'扭矩',rpm:'转速',bpm:'冲击频率',kg:'重量',ah:'电池容量',bv:'电池电压',
    s:'规格',u:'链接',en:'英文名',type:'品牌类型',count:'型号数',company:'公司',group:'集团',
    year:'年份',status:'状态',path:'文件',code:'编号',test_type:'测试类型',std:'适用标准',
    equipment:'设备',product:'产品类别',model:'型号',item:'项目',cause:'原因',avoid:'规避',
    dept:'部门',sev:'严重度',date:'日期',basis:'依据',difficulty:'难度',verify:'核验'};
  return m[k]||k;
}

// ---------- 侧栏 ----------
function buildTypeList(){
  const box=document.getElementById('type-list');
  Object.keys(TYPE_STYLE).forEach(t=>{
    const cnt=G.meta.types[t]||0; if(!cnt)return;
    const el=document.createElement('div');
    el.className='type-chip';
    el.innerHTML=`<span class="dot" style="background:${TYPE_STYLE[t].c}"></span>${TYPE_LABEL[t]||t}<span class="cnt">${cnt}</span>`;
    el.onclick=()=>focusType(t);
    box.appendChild(el);
  });
}
function focusType(t){
  const ids=G.nodes.filter(n=>n.t===t).slice(0,30);
  visible=new Set([nidRoot(),...ids.map(n=>n.id)]);
  // 补充这些节点的直接邻居
  ids.forEach(n=>{ [...(adj[n.id]?.in||[]),...(adj[n.id]?.out||[])].slice(0,6).forEach(e=>{
    const o=e.s===n.id?e.t:e.s; if(visible.size<180) visible.add(o);
  });});
  seedPositions(); alpha=1;kick(); setTimeout(fitView,300);
}
function buildLegend(){
  const box=document.getElementById('legend');
  const lines=[
    ['#f59e0b','实体间关系（点击高亮）'],['#22d3ee','功能 → 通过运动方式'],
    ['#f97316','零部件系统 → 包含部件'],['#c084fc','测试用例/知识点 → 依据标准']
  ];
  box.innerHTML=lines.map(l=>`<div><i style="background:${l[0]}"></i>${l[1]}</div>`).join('');
}

init();
})();
