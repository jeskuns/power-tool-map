/* 电动工具知识图谱 — 零依赖 Canvas 力导向引擎 */
(function(){
'use strict';

// 类型形状与基础尺寸（颜色由主题调色板决定）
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
  TestModel:   {c:'#5eead4', r:8,  s:'circle'},
  TestCase:    {c:'#6ee7b7', r:8,  s:'circle'},
  FailureCase: {c:'#f87171', r:10, s:'circle'},
  Equipment:   {c:'#94a3b8', r:9,  s:'circle'},
  KnowledgePoint:{c:'#e879f9', r:7, s:'circle'},
  KPDomain:    {c:'#a21caf', r:10, s:'circle'},
  EqCategory:  {c:'#64748b', r:11, s:'diamond'},
  Material:    {c:'#fbbf24', r:10, s:'diamond'},
  FailureMode: {c:'#ef4444', r:10, s:'circle'},
  TopCategory: {c:'#e0b050', r:18, s:'diamond'},
  SubCategory: {c:'#c9a66b', r:10, s:'circle'},
  ProductVariety:{c:'#79aacb', r:12, s:'circle'},
  Property:    {c:'#8ec0aa', r:9, s:'circle'},
  ControlFeature:{c:'#a292c9', r:9, s:'circle'},
  IndustrialBase:{c:'#fbbf24', r:16, s:'diamond'},
  Supplier:    {c:'#fb923c', r:11, s:'circle'},
  TestSolution:{c:'#5eead4', r:13, s:'circle'},
  Clause:      {c:'#c4b5fd', r:9,  s:'circle'},
  ProcessStep: {c:'#7dd3fc', r:12, s:'diamond'},
  DemandTier:  {c:'#fbbf24', r:13, s:'diamond'},
  SubBrand:    {c:'#7dd3fc', r:9,  s:'circle'},
  Accessory:   {c:'#fb923c', r:9,  s:'circle'},
  MeasuringTool:{c:'#94a3b8', r:9, s:'circle'},
  StructuralForm:{c:'#f59e0b', r:11, s:'diamond'},
  Transmission:{c:'#fb923c', r:10, s:'circle'},
  ProtectionStructure:{c:'#f472b6', r:10, s:'circle'},
  ErgonomicFeature:{c:'#4ade80', r:9, s:'circle'},
  HazardType:  {c:'#ef4444', r:11, s:'diamond'},
  ProtectionReq:{c:'#34d399', r:10, s:'circle'},
  ManufacturingProcess:{c:'#fbbf24', r:10, s:'diamond'},
  AssemblyProcess:{c:'#fb923c', r:10, s:'circle'},
  SurfaceProcess:{c:'#facc15', r:9, s:'circle'},
  OEMFactory:  {c:'#fbbf24', r:12, s:'diamond'},
  SalesChannel:{c:'#2dd4bf', r:10, s:'circle'},
  WorkEnvironment:{c:'#67e8f9', r:10, s:'diamond'},
  OperationStep:{c:'#7dd3fc', r:10, s:'circle'},
  MaintenanceAction:{c:'#4ade80', r:10, s:'circle'},
  RepairPlan:  {c:'#6ee7b7', r:10, s:'circle'},
  ServiceLife: {c:'#f87171', r:9, s:'circle'},
  CompetitorPair:{c:'#c084fc', r:10, s:'circle'},
  Perspective: {c:'#f0b45b', r:17, s:'diamond'},
  PatentClue:  {c:'#c4b5fd', r:11, s:'circle'},
  PatentDirection:{c:'#a78bfa', r:11, s:'diamond'},
  TalentRole:  {c:'#7dd3fc', r:11, s:'circle'},
  TalentNote:  {c:'#94a3b8', r:9, s:'circle'}
};
// 三套护眼配色：暗色（柔和墨蓝）/ 亮色（暖米纸）/ 彩色（低饱和莫兰迪）
const PALETTES = {
  dark: {
    Root:'#d9a758',PartGroup:'#d18a62',Part:'#c97f66',Function:'#6bb3c4',Motion:'#82c3cf',
    Principle:'#a292c9',SafetyClass:'#c98fa8',PowerSource:'#83b894',UseDomain:'#6eb2a8',
    Brand:'#79aacb',Company:'#8b9ac9',Category:'#cdb36b',Model:'#7da6cc',Standard:'#ae91c4',
    TestItem:'#7cb59c',TestModel:'#6fb8ac',TestCase:'#8ec0aa',FailureCase:'#c97b7b',Equipment:'#98a6b5',
    KnowledgePoint:'#c28fc0',KPDomain:'#a47dae',EqCategory:'#8392a2',
    Material:'#d0b06c',FailureMode:'#c87a7a',
    TopCategory:'#d9a758',SubCategory:'#bfa77c',ProductVariety:'#79aacb',
    Property:'#8ec0aa',ControlFeature:'#a292c9',
    IndustrialBase:'#d9a94e',Supplier:'#c98a5e',
    TestSolution:'#77b8a8',Clause:'#a48fc4',ProcessStep:'#7aa9c9',
    DemandTier:'#d9a94e',SubBrand:'#79aacb',Accessory:'#d18a62',MeasuringTool:'#98a6b5',
    StructuralForm:'#d9a758',Transmission:'#c97f66',ProtectionStructure:'#c98fa8',
    ErgonomicFeature:'#83b894',HazardType:'#c87a7a',ProtectionReq:'#7cb59c',
    ManufacturingProcess:'#d0b06c',AssemblyProcess:'#c98a5e',SurfaceProcess:'#cdb36b',
    OEMFactory:'#d9a94e',SalesChannel:'#6eb2a8',WorkEnvironment:'#82c3cf',
    OperationStep:'#7aa9c9',MaintenanceAction:'#83b894',RepairPlan:'#8ec0aa',
    ServiceLife:'#c97b7b',CompetitorPair:'#ae91c4',
    Perspective:'#e8b96a',PatentClue:'#b49ed0',PatentDirection:'#a292c9',
    TalentRole:'#7aa9c9',TalentNote:'#98a6b5'
  },
  light: {
    Root:'#a8742c',PartGroup:'#b36a45',Part:'#a95f45',Function:'#3d8a9c',Motion:'#4b98a4',
    Principle:'#7b6aa8',SafetyClass:'#a86b85',PowerSource:'#52875e',UseDomain:'#438a7f',
    Brand:'#457d9e',Company:'#5d6ea8',Category:'#9c7d30',Model:'#4d79a8',Standard:'#84659e',
    TestItem:'#4b8a72',TestModel:'#3f867b',TestCase:'#5e9b83',FailureCase:'#b35e5e',Equipment:'#6b7a8a',
    KnowledgePoint:'#9a6498',KPDomain:'#825b8e',EqCategory:'#617082',
    Material:'#9c7a35',FailureMode:'#ad5b5b',
    TopCategory:'#a8742c',SubCategory:'#977f56',ProductVariety:'#457d9e',
    Property:'#4b8a72',ControlFeature:'#7b6aa8',
    IndustrialBase:'#a8802c',Supplier:'#b06a45',
    TestSolution:'#4b8a72',Clause:'#7365a6',ProcessStep:'#457d9e',
    DemandTier:'#a8802c',SubBrand:'#457d9e',Accessory:'#a95f45',MeasuringTool:'#6b7a8a',
    StructuralForm:'#a8742c',Transmission:'#a95f45',ProtectionStructure:'#a86b85',
    ErgonomicFeature:'#52875e',HazardType:'#ad5b5b',ProtectionReq:'#4b8a72',
    ManufacturingProcess:'#9c7a35',AssemblyProcess:'#b06a45',SurfaceProcess:'#9c7d30',
    OEMFactory:'#a8802c',SalesChannel:'#438a7f',WorkEnvironment:'#4b98a4',
    OperationStep:'#457d9e',MaintenanceAction:'#52875e',RepairPlan:'#5e9b83',
    ServiceLife:'#b35e5e',CompetitorPair:'#84659e',
    Perspective:'#a8742c',PatentClue:'#84659e',PatentDirection:'#7b6aa8',
    TalentRole:'#457d9e',TalentNote:'#6b7a8a'
  },
  color: {
    Root:'#d48a6a',PartGroup:'#dd9b72',Part:'#e2b07a',Function:'#6bb8c4',Motion:'#7fc9cf',
    Principle:'#a796cf',SafetyClass:'#d994b0',PowerSource:'#8fbe92',UseDomain:'#7cc2b2',
    Brand:'#7ab0d4',Company:'#949bd0',Category:'#dcc47a',Model:'#8aaad8',Standard:'#c39ad4',
    TestItem:'#87c2a5',TestModel:'#7bc3b4',TestCase:'#9ccdb5',FailureCase:'#d98c8c',Equipment:'#a9b4c0',
    KnowledgePoint:'#d294c4',KPDomain:'#b989c8',EqCategory:'#96a3b2',
    Material:'#d6b884',FailureMode:'#d78787',
    TopCategory:'#d48a6a',SubCategory:'#c9ac86',ProductVariety:'#7ab0d4',
    Property:'#87c2a5',ControlFeature:'#a796cf',
    IndustrialBase:'#d6ab6e',Supplier:'#dd9b72',
    TestSolution:'#87c2a5',Clause:'#b3a2d8',ProcessStep:'#7ab0d4',
    DemandTier:'#d6ab6e',SubBrand:'#7ab0d4',Accessory:'#dd9b72',MeasuringTool:'#a9b4c0',
    StructuralForm:'#d48a6a',Transmission:'#e2b07a',ProtectionStructure:'#d994b0',
    ErgonomicFeature:'#8fbe92',HazardType:'#d78787',ProtectionReq:'#87c2a5',
    ManufacturingProcess:'#d6b884',AssemblyProcess:'#dd9b72',SurfaceProcess:'#dcc47a',
    OEMFactory:'#d6ab6e',SalesChannel:'#7cc2b2',WorkEnvironment:'#7fc9cf',
    OperationStep:'#7ab0d4',MaintenanceAction:'#8fbe92',RepairPlan:'#9ccdb5',
    ServiceLife:'#d98c8c',CompetitorPair:'#c39ad4',
    Perspective:'#d48a6a',PatentClue:'#b3a2d8',PatentDirection:'#a796cf',
    TalentRole:'#7ab0d4',TalentNote:'#a9b4c0'
  }
};
const THEME_CANVAS = {
  dark:  {edge:'rgba(150,164,181,.16)',edgeHi:'rgba(217,167,88,.85)',labelBg:'rgba(28,36,46,.82)',
          labelHiBg:'rgba(34,43,54,.95)',labelText:'rgba(217,225,234,.9)',labelHi:'#e3bc7a',
          imgBg:'#f4f6f8',imgModelBg:'#1b222c',glow:3},
  light: {edge:'rgba(90,102,118,.18)',edgeHi:'rgba(181,122,52,.85)',labelBg:'rgba(251,249,245,.9)',
          labelHiBg:'rgba(255,253,249,.97)',labelText:'#3b4854',labelHi:'#a8742c',
          imgBg:'#fffdf9',imgModelBg:'#fffdf9',glow:0},
  color: {edge:'rgba(110,125,145,.16)',edgeHi:'rgba(192,107,120,.85)',labelBg:'rgba(250,251,252,.9)',
          labelHiBg:'rgba(255,255,255,.97)',labelText:'#35404f',labelHi:'#c06b78',
          imgBg:'#ffffff',imgModelBg:'#ffffff',glow:0}
};
let theme = 'dark';
const TYPE_LABEL = {
  Root:'根',PartGroup:'零部件系统',Part:'零部件',Function:'功能',Motion:'运动方式',
  Principle:'技术原理',SafetyClass:'防护等级',PowerSource:'动力源',UseDomain:'用途领域',
  Brand:'品牌',Company:'集团',Category:'品类',Model:'型号',Standard:'标准',
  TestItem:'测试项目',TestModel:'受试机型',TestCase:'测试用例',FailureCase:'失效案例',Equipment:'设备',
  KnowledgePoint:'知识点',KPDomain:'知识点领域',EqCategory:'设备类别',
  Material:'材料',FailureMode:'失效模式',TopCategory:'顶层类目',SubCategory:'子类目',
  ProductVariety:'产品品种',Property:'功能参数',ControlFeature:'控制功能',
  IndustrialBase:'产业基地',Supplier:'供应商',
  TestSolution:'测试方案',Clause:'标准条款',ProcessStep:'流程步骤',
  DemandTier:'需求层级',SubBrand:'子品牌',Accessory:'配件耗材',MeasuringTool:'测量工具',
  StructuralForm:'结构形式',Transmission:'传动方式',ProtectionStructure:'防护结构',
  ErgonomicFeature:'人机与外观',HazardType:'危险类型',ProtectionReq:'防护要求',
  ManufacturingProcess:'制造工艺',AssemblyProcess:'装配工艺',SurfaceProcess:'表面处理工艺',
  OEMFactory:'代工厂',SalesChannel:'销售渠道',WorkEnvironment:'作业环境',
  OperationStep:'操作步骤',MaintenanceAction:'维护保养',RepairPlan:'维修方案',
  ServiceLife:'使用寿命',CompetitorPair:'竞品关系',
  Perspective:'部门视角',PatentClue:'公开专利线索',PatentDirection:'专利保护方向',
  TalentRole:'岗位方向',TalentNote:'人才线索说明'
};
const CORE_TYPES = ['Root','TopCategory','PartGroup','Part','Function','Motion','Principle',
  'SafetyClass','PowerSource','UseDomain','Category','Brand','Company','TestItem','KPDomain',
  'EqCategory','Material','FailureMode','ProductVariety','IndustrialBase','Supplier','ProcessStep'];

let G = {nodes:[],edges:[]}, byId={}, adj={}, visible=new Set(), focusId=null, ROOT_ID=null;
let treePath=[], treeDepth={}, treeCapped=0, treeTotal=0, drillOffset={}, extraIds=new Set(), drilled={}, crumbHint='';
let TOP_CATS=[]; // 13 个产业大类，初始均匀铺开作种子，之后自由受力可被推开让路
let PERSPECTIVES=[]; // 10 个部门视角入口
let activePerspective=null;
let treeChildren={}, treeCount={}, treeOpen=new Set();
let layoutMode='dynamic';
const MODES=[
  ['dynamic','动态图谱'],['tree','树状图'],['mindmap','思维导图'],['fishbone','鱼骨图'],
  ['org','组织结构'],['bracket','括号图'],['nested','嵌套图'],['sunburst','旭日图'],
  ['pyramid','金字塔'],['funnel','漏斗'],['onion','洋葱圈']
];
let canvas, ctx, W, H, dpr=1;
let tx=0, ty=0, scale=1;
let nodeList=[], edgeList=[], imgCache={};
// 图片内嵌分片：路径索引 + 分片缓存
let imgIndex={}, shardCache={}, shardLoading={};
let hoverId=null, selectedId=null;
let dragNode=null, panning=false, lastX=0, lastY=0;
let raf=null, alpha=1;
const PREFETCH = 240; // 每节点最多展示的邻居数
// 全量全景渲染：节点超过阈值即切换为「全坐标布局 + 空间索引 + 位图缓存」，不做 O(n²) 力导向
const MAX_FORCE = 420;
const BAKE_SWITCH = 0.32;
const CELL = 64;
let FULL=false, layoutCache={}, spatial=null, bake={key:null};
let iconCache=new Map(), lastFrameAt=0, drawErrors=0;

// ---------- 初始化 ----------
async function init(){
  canvas = document.getElementById('graph');
  ctx = canvas.getContext('2d');
  resize();
  window.addEventListener('resize', resize);
  if(window.ResizeObserver) new ResizeObserver(()=>resize()).observe(document.getElementById('canvas-wrap'));
  bindUI();
  // 图片路径索引与图谱数据并行加载（索引仅 0.8MB，不阻塞渲染）
  fetch('data/images/index.json?v=20261224c').then(r=>r.json()).then(m=>{imgIndex=m;}).catch(()=>{});
  try{
    const resp = await fetch('data/graph.json?v=20261224c');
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
  applyTheme(loadTheme());
  activePerspective=PERSPECTIVES[0]?.id||null;
  buildPerspectiveBar(); buildModeBar(); buildLensPanel();
  animateNumber(document.getElementById('stat-nodes'), G.meta.nodes);
  animateNumber(document.getElementById('stat-edges'), G.meta.edges);
  buildMiniStats();
  buildTree();
  document.getElementById('meta-info').textContent =
    `${Object.keys(G.meta.types).length} 类实体 · ${Object.keys(G.meta.rels).length} 种关系 · 全图零孤立`;
  const hashId=(location.hash.match(/^#node=(.+)$/)||[])[1];
  resetView();
  if(hashId){
    try{ const target=decodeURIComponent(hashId); if(byId[target]) jumpTo(target); }catch(e){}
  }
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
  byId={}; adj={}; ROOT_ID=null;
  G.nodes.forEach(n=>{ byId[n.id]=n; adj[n.id]={in:[],out:[]}; n.x=undefined; n.y=undefined; n.vx=0; n.vy=0;
    if(n.t==='Root') ROOT_ID=n.id; });
  G.edges.forEach(e=>{
    if(adj[e.s]&&adj[e.t]){ adj[e.s].out.push(e); adj[e.t].in.push(e); }
  });
  // 顶层类目按数据顺序取 13 个，仅用于初始种子布局；部门视角按 order 排序
  TOP_CATS=G.nodes.filter(n=>n.t==='TopCategory');
  PERSPECTIVES=G.nodes.filter(n=>n.t==='Perspective')
    .sort((a,b)=>(a.p?.order||0)-(b.p?.order||0));
  // 知识树：按唯一「层级」边建立父子索引并自底向上统计后代数量
  treeChildren={}; treeCount={};
  G.nodes.forEach(n=>{ treeChildren[n.id]=[]; treeCount[n.id]=1; });
  G.edges.forEach(e=>{ if(e.r===HIER_REL && treeChildren[e.s]) treeChildren[e.s].push(e.t); });
  G.nodes.slice().sort((a,b)=>(b.p?.hier_level||0)-(a.p?.hier_level||0)).forEach(n=>{
    const kids=treeChildren[n.id]; if(!kids||!kids.length) return;
    kids.sort((a,b)=>(treeCount[b]||1)-(treeCount[a]||1));
    treeCount[n.id]=1+kids.reduce((s,c)=>s+(treeCount[c]||1),0);
  });
  treeOpen=new Set([nidRoot(),...TOP_CATS.map(n=>n.id)]);
}

// ---------- 视图管理：开屏即全量铺开全部节点 ----------
function resetView(){
  const rid=nidRoot();
  tx=0; ty=0; scale=1;
  selectedId=null; document.getElementById('detail').classList.add('hidden');
  treePath=rid?[rid]:[]; treeDepth={}; treeCapped=0; treeTotal=0; drillOffset={}; extraIds=new Set(); drilled={}; crumbHint='';
  try{ history.replaceState(null,'',location.pathname+location.search); }catch(e){}
  // 全量铺开：所有节点、11 种显示形式一律入图，不再抽样截断
  visible=new Set(G.nodes.map(n=>n.id));
  FULL=visible.size>MAX_FORCE;
  const pv=activePerspective?byId[activePerspective]:null;
  if(pv) treePath=[rid,pv.id].filter(Boolean);
  focusId=pv?pv.id:rid;
  crumbHint=`已全量铺开 ${G.meta.nodes.toLocaleString('en-US')} 个节点 · 单击逐级聚焦，滚轮缩放，⤢ 回到全景`;
  if(pv) crumbHint=`${pv.p?.role||pv.n}视角 · ${crumbHint}`;
  if(FULL){
    applyFullPositions(layoutMode);
    fitView();
  }else{
    seedPositions(); placeTopCats(); alpha=1;
    setTimeout(fitCore,60);
  }
  kick();
  updateCrumb();
}
function nidRoot(){ return ROOT_ID; }

// 计算并缓存某个形态下全部节点的确定性坐标（与视口大小无关，便于位图缓存）
function applyFullPositions(mode){
  if(!window.GraphLayouts) return;
  if(!layoutCache[mode]) layoutCache[mode]=window.GraphLayouts.compute(mode,layoutInfo());
  const pos=layoutCache[mode];
  G.nodes.forEach(n=>{
    const p=pos[n.id];
    if(p&&Number.isFinite(p.x)&&Number.isFinite(p.y)){ n.x=p.x; n.y=p.y; }
    else { n.x=0; n.y=0; }
    n.vx=0; n.vy=0;
  });
  buildSpatial();
  bake.key=null;
}
// 空间哈希：25404 节点也能 O(1) 命中点击
function buildSpatial(){
  spatial=new Map();
  G.nodes.forEach(n=>{
    const k=(Math.floor(n.x/CELL))+','+(Math.floor(n.y/CELL));
    let arr=spatial.get(k); if(!arr){arr=[];spatial.set(k,arr);}
    arr.push(n.id);
  });
}
function spatialNear(x,y,rad){
  if(!spatial) return [];
  const c0=Math.floor((x-rad)/CELL), c1=Math.floor((x+rad)/CELL);
  const r0=Math.floor((y-rad)/CELL), r1=Math.floor((y+rad)/CELL);
  const out=[];
  for(let cx=c0;cx<=c1;cx++) for(let cy=r0;cy<=r1;cy++){
    const arr=spatial.get(cx+','+cy); if(arr) out.push(...arr);
  }
  return out;
}
// 全量模式位图缓存：一次性把 8.5 万条边 + 2.5 万个节点烘焙到离屏画布，缩放/平移时只做一次 drawImage
function ensureBake(){
  const key=layoutMode+'|'+theme;
  if(bake.key===key&&bake.canvas) return;
  const pos=layoutCache[layoutMode]; if(!pos) return;
  let minx=1e9,miny=1e9,maxx=-1e9,maxy=-1e9;
  G.nodes.forEach(n=>{ minx=Math.min(minx,n.x);maxx=Math.max(maxx,n.x);miny=Math.min(miny,n.y);maxy=Math.max(maxy,n.y); });
  const pad=120; minx-=pad;miny-=pad;maxx+=pad;maxy+=pad;
  const w=maxx-minx, h=maxy-miny;
  const bs=Math.min(.42, 3600/Math.max(w,h));
  const cvs=document.createElement('canvas');
  cvs.width=Math.max(1,Math.ceil(w*bs)); cvs.height=Math.max(1,Math.ceil(h*bs));
  const b=cvs.getContext('2d');
  b.scale(bs,bs); b.translate(-minx,-miny);
  // 连线：按样式批量成一条 path，避免 8.5 万次 stroke()
  const tc=THEME_CANVAS[theme];
  // 远景只烘焙单父「层级」骨架线，避免 8.5 万条跨类语义线交织成摩尔纹；放大后自动显示全量连线
  b.globalAlpha=.55; b.strokeStyle=tc.edge; b.lineWidth=Math.max(1.2,1/bs)*0.65;
  b.beginPath();
  G.edges.forEach(e=>{
    if(e.r!==HIER_REL) return;
    const a=byId[e.s],d=byId[e.t]; if(!a||!d) return;
    b.moveTo(a.x,a.y);b.lineTo(d.x,d.y);
  });
  b.stroke(); b.globalAlpha=1;
  // 节点：按类型批量填充，颜色与形状一致
  const groups={};
  G.nodes.forEach(n=>{ (groups[n.t]||(groups[n.t]=[])).push(n); });
  Object.keys(groups).forEach(t=>{
    const st=TYPE_STYLE[t]||{c:'#888',r:8,s:'circle'};
    b.fillStyle=st.c; b.beginPath();
    groups[t].forEach(n=>{
      const r=bakeRadius(n,st);
      if(st.s==='diamond'){ b.moveTo(n.x,n.y-r);b.lineTo(n.x+r,n.y);b.lineTo(n.x,n.y+r);b.lineTo(n.x-r,n.y);b.closePath(); }
      else if(st.s==='star'){
        for(let i=0;i<10;i++){ const a=i*Math.PI/5-Math.PI/2, rr=i%2?r*0.45:r;
          const px=n.x+Math.cos(a)*rr,py=n.y+Math.sin(a)*rr; i?b.lineTo(px,py):b.moveTo(px,py); }
        b.closePath();
      }else{ b.moveTo(n.x+r,n.y); b.arc(n.x,n.y,r,0,Math.PI*2); }
    });
    b.fill();
  });
  bake={key,canvas:cvs,scale:bs,x:minx,y:miny,w,h};
}
function degree(id){ return (adj[id]?adj[id].in.length+adj[id].out.length:0); }
function parentOf(id){ const e=(adj[id]?.in||[]).find(x=>x.r===HIER_REL); return e?e.s:null; }
function topOf(id){ return byId[id]?.p?.hier_top||''; }

// ---------- 严格分级下钻：只沿唯一「层级」边，大类→中类→小类→实体→实例 ----------
// 其它 60+ 语义关系（供货、适用、竞品、依据标准等）保留为「关联」，供双击/⊕ 自由探索，不混入层级
const HIER_REL = '层级';
const DOWN_RELS = { '层级':0, '视角入口':1 }; // 兼容路径计算
const DOWN_CAP = 64;
function hierarchyChildren(id, offset){
  offset=offset||0;
  const out=[], seen=new Set();
  const pathSet=new Set(treePath);
  const push=(other,rel,prio)=>{
    if(!other||other===id||seen.has(other)||pathSet.has(other)||!byId[other]) return;
    seen.add(other); out.push({id:other,rel,dir:'→',prio});
  };
  (adj[id]?.out||[]).forEach(e=>{
    if(e.r===HIER_REL) push(e.t, e.r, 0);
    else if(e.r==='视角入口') push(e.t, e.r, 1); // 点部门视角节点：直接长出该视角的入口
  });
  out.sort((a,b)=>a.prio-b.prio || degree(b.id)-degree(a.id));
  treeTotal=out.length;
  treeCapped=Math.max(0,out.length-offset-DOWN_CAP);
  return out.slice(offset,offset+DOWN_CAP);
}
function updateCrumb(){
  const el=document.getElementById('crumb'); if(!el) return;
  const parts=treePath.map((id,i)=>{
    const n=byId[id]; if(!n) return '';
    const cur=i===treePath.length-1?' cur':'';
    return `<button class="cb${cur}" data-id="${id}" title="${esc(n.n)}">${esc(n.n)}</button>`;
  }).filter(Boolean);
  el.innerHTML=parts.join('<span class="sep">›</span>')+
    `<span class="cnext">${crumbHint?(' · '+crumbHint):''}</span>`;
  el.querySelectorAll('.cb').forEach(b=>{
    b.onclick=()=>{ const i=treePath.indexOf(b.dataset.id); if(i>=0) drillDown(treePath[i]); };
  });
}
// 逐级下钻：全量模式=聚焦该节点整棵子树（所有节点始终可见）；精简模式=从父节点旁生长
function drillDown(id, opts){
  opts=opts||{};
  const rid=nidRoot();
  if(!byId[id]) return 0;
  if(FULL){
    treePath=pathToRoot(id);
    focusId=id;
    const kids=(treeChildren[id]||[]).length;
    crumbHint=kids?`全量可见 · 已聚焦「${byId[id].n}」及 ${treeCount[id]-1} 个下级`
                :'全量可见 · 已定位末级实体，点「展开关联」高亮语义关系';
    focusBranch(id);
    select(id); updateCrumb();
    return 0;
  }
  // 面包屑路径：根 → 当前节点（仅用于显示，不控制可见集）
  if(!treePath.includes(id)){
    if(treePath.includes(rid)) treePath=treePath.slice(0,treePath.indexOf(rid)+1);
    else treePath=[rid];
    treePath.push(id);
  }else{
    treePath=treePath.slice(0,treePath.indexOf(id)+1);
  }
  const n=byId[id];
  if(n.x===undefined||!isFinite(n.x)||!isFinite(n.y)){
    const a=Math.random()*Math.PI*2; n.x=W/2+Math.cos(a)*60; n.y=H/2+Math.sin(a)*60;
  }
  visible.add(id);
  const off=drillOffset[id]||0;
  const children=hierarchyChildren(id,off);
  const added=[];
  children.forEach((c,i)=>{
    if(visible.has(c.id)) return;
    const m=byId[c.id];
    // 从父节点附近飞入，力导向随后把它们推开
    const a=anchorFor(n.id,i,children.length);
    m.x=n.x+Math.cos(a)*70; m.y=n.y+Math.sin(a)*70; m.vx=0; m.vy=0;
    visible.add(c.id); added.push(c.id); treeDepth[c.id]=treePath.length;
  });
  if(added.length||children.length) drillOffset[id]=off+children.length;
  if(added.length){
    drilled[id]=(drilled[id]||[]).concat(added);
    crumbHint=`已长出下一级 ${added.length} 项${treeCapped>0?'（另有 '+treeCapped+' 项）':''}`;
  }else if(children.length){
    crumbHint=`下一级 ${children.length} 项已展开${treeCapped>0?'（另有 '+treeCapped+' 项）':''}，可继续点子节点`;
  }else{
    crumbHint=treeTotal?'下一级已全部展开，可继续点子节点':'层级已到末级，可点「展开关联」继续探索';
  }
  focusId=id;
  alpha=Math.max(alpha,.85); kick();
  select(id); updateCrumb();
  relayoutIfStatic();
  if(opts.focus) centerOn(id);
  return added.length;
}
// 同一父节点的多个孩子沿圆周均匀散开，避免全挤在一个方向
function anchorFor(parentId,i,total){
  const base=byId[parentId];
  const seed=base&&isFinite(base.x)?Math.atan2(base.y-H/2,base.x-W/2):-Math.PI/2;
  const spread=Math.min(Math.PI*2, 0.7+total*0.12);
  return seed + (total<=1?0:(i/(total-1)-0.5)*spread);
}
// 双击 / ⊕：叠加该节点的全部邻居（不限语义方向），自由探索
function expandNeighbors(){
  const id=selectedId||treePath[treePath.length-1]||nidRoot();
  if(!byId[id]) return;
  if(FULL){
    const inc=[...(adj[id]?.in||[]),...(adj[id]?.out||[])];
    crumbHint=`已高亮「${byId[id].n}」的 ${inc.length} 条关联 · 全量节点始终可见`;
    updateCrumb(); select(id); kick();
    return;
  }
  const n=byId[id];
  if(n.x===undefined||!isFinite(n.x)||!isFinite(n.y)){
    n.x=W/2; n.y=H/2;
  }
  visible.add(id);
  const inc=[...(adj[id]?.in||[]),...(adj[id]?.out||[])];
  let added=0;
  for(const e of inc){
    const other=e.s===id?e.t:e.s;
    if(visible.has(other)||!byId[other]) continue;
    const m=byId[other];
    const a=Math.random()*Math.PI*2, r=60+Math.random()*70;
    m.x=n.x+Math.cos(a)*r; m.y=n.y+Math.sin(a)*r; m.vx=0; m.vy=0;
    visible.add(other); added++;
    if(added>=PREFETCH) break;
  }
  treeCapped=Math.max(0, inc.length-added);
  crumbHint=`已叠加 ${added} 个邻居${treeCapped>0?'（另有 '+treeCapped+' 项）':''}`;
  alpha=Math.max(alpha,.85); kick();
  updateCrumb();
  relayoutIfStatic();
  if(selectedId) select(selectedId);
}

// 分层环带种子：根居中 → 13 大类第一环 → 子类目第二环 → 实体沿所属大类扇区向外生长
function catRingRadius(){ return Math.max(150, Math.min(W,H)*0.20); }
function placeTopCats(){
  const cx=W/2, cy=H/2, R=catRingRadius(), n=TOP_CATS.length;
  TOP_CATS.forEach((m,i)=>{
    const a=-Math.PI/2 + i*Math.PI*2/Math.max(n,1);
    m.x=cx+Math.cos(a)*R; m.y=cy+Math.sin(a)*R; m.vx=0; m.vy=0;
    m._angle=a; treeDepth[m.id]=1;
  });
}
function seedPositions(){
  const cx=W/2, cy=H/2, R1=catRingRadius(), R2=Math.max(250,Math.min(W,H)*0.36),
        R3=Math.max(320,Math.min(W,H)*0.46);
  const angleOf={};
  TOP_CATS.forEach((m,i)=>{ angleOf[m.id]=-Math.PI/2+i*Math.PI*2/Math.max(TOP_CATS.length,1); });
  visible.forEach(id=>{
    const n=byId[id]; if(!n) return;
    const lv=n.p?.hier_level||0;
    if(n.t==='Perspective'){ n.x=cx; n.y=cy+R1*0.55; }
    else if(lv===0){ n.x=cx; n.y=cy; }
    else if(lv===1 && n.t==='TopCategory'){
      const a=angleOf[id]??-Math.PI/2; n.x=cx+Math.cos(a)*R1; n.y=cy+Math.sin(a)*R1;
    }else if(n.t==='SubCategory'){
      const p=parentOf(id), base=angleOf[p]??-Math.PI/2;
      const sibs=(treeChildren[p]||[]).filter(k=>visible.has(k));
      const idx=sibs.indexOf(id);
      const spread=Math.min(0.42,0.055*Math.max(sibs.length-1,0));
      const a=base+(sibs.length>1?(idx/(sibs.length-1)-0.5)*spread:0);
      const r=(lv>=3?R2*1.16:R2);
      n.x=cx+Math.cos(a)*r; n.y=cy+Math.sin(a)*r;
    }else{
      const ti=TOP_CATS.findIndex(t=>t.n===topOf(id));
      const base=ti>=0?angleOf[TOP_CATS[ti].id]:Math.random()*Math.PI*2;
      const a=base+(Math.random()-0.5)*0.45;
      n.x=cx+Math.cos(a)*(R3+(Math.random()-0.5)*R3*0.22);
      n.y=cy+Math.sin(a)*(R3+(Math.random()-0.5)*R3*0.22);
    }
    n.vx=0;n.vy=0;
  });
}

// 搜索跳转：定位节点并叠加它的邻居（不替换现有图）
function expandNode(id, opts){
  opts=opts||{};
  const n=byId[id]; if(!n) return 0;
  if(FULL){
    if(opts.focus){ focusId=id; centerOn(id); }
    return 0;
  }
  if(n.x===undefined||!isFinite(n.x)||!isFinite(n.y)){
    const a=Math.random()*Math.PI*2, r=60+Math.random()*140;
    n.x=W/2+Math.cos(a)*r; n.y=H/2+Math.sin(a)*r;
  }
  visible.add(id);
  const inc=[...(adj[id]?.in||[]),...(adj[id]?.out||[])];
  let added=0;
  for(const e of inc){
    const other = e.s===id?e.t:e.s;
    if(!visible.has(other) && added<PREFETCH){
      const m=byId[other];
      const a=Math.random()*Math.PI*2, r=55+Math.random()*70;
      m.x=n.x+Math.cos(a)*r; m.y=n.y+Math.sin(a)*r; m.vx=0; m.vy=0;
      visible.add(other); added++;
    }
  }
  if(added){ alpha=Math.max(alpha,.75); kick(); }
  relayoutIfStatic();
  if(opts.focus){ focusId=id; centerOn(id); }
  return added;
}
// 右键收起：优先收起该节点下钻长出的子树，其次收起它的邻居
function collapseNode(id){
  if(!byId[id]) return;
  if(FULL){
    // 全量模式不删节点：沿面包屑退回上级视口，防止误操作「清屏」
    const p=treePath[treePath.length-2];
    if(p&&byId[p]){ treePath=pathToRoot(p); focusId=p; focusBranch(p); crumbHint=`已退回「${byId[p].n}」全景 · 节点全量保留`; }
    else { fitView(); crumbHint='已回到全量全景 · 节点全量保留'; }
    updateCrumb(); if(selectedId) select(selectedId);
    return;
  }
  const kids=drilled[id];
  if(kids && kids.length){
    // 递归收起整棵下钻子树（只删由下钻加入、且没有被别处复用的节点）
    const kill=new Set();
    const collect=x=>{ (drilled[x]||[]).forEach(k=>{ if(byId[k]&&!isPinned(k)){ kill.add(k); collect(k); } }); };
    kids.forEach(k=>{ if(byId[k]&&!isPinned(k)){ kill.add(k); collect(k); } });
    kill.forEach(k=>visible.delete(k));
    delete drilled[id]; delete drillOffset[id];
    kids.forEach(k=>{ delete drilled[k]; delete drillOffset[k]; });
    extraIds=new Set(); crumbHint='已收起该分支';
    const i=treePath.indexOf(id);
    if(i>0) treePath=treePath.slice(0,i+1);
    alpha=Math.max(alpha,.7); kick(); updateCrumb();
    relayoutIfStatic();
    if(selectedId) select(selectedId);
    return;
  }
  const inc=[...(adj[id]?.in||[]),...(adj[id]?.out||[])];
  let removed=0;
  for(const e of inc){
    const other=e.s===id?e.t:e.s;
    if(other!==id && visible.has(other) && !isPinned(other)){
      let protected_=false;
      for(const k in drilled){ if(drilled[k].includes(other)){ protected_=true; break; } }
      if(!protected_){ visible.delete(other); removed++; }
    }
  }
  if(removed){ alpha=Math.max(alpha,.6); kick(); updateCrumb(); }
}
function isPinned(id){
  // 骨架节点始终保留，防止收起操作清空画布
  const t=byId[id]?.t;
  return CORE_TYPES.includes(t)||t==='TopCategory'||t==='SubCategory'||t==='Perspective';
}
function expandAll(){ expandNeighbors(); }

// ---------- 力导向模拟 ----------
function tick(){
  if(FULL || layoutMode!=='dynamic') return; // 全量全景与静态形态按确定性坐标固定，无 O(n²) 力导向
  const ids=[...visible].filter(id=>byId[id]&&isFinite(byId[id].x)&&isFinite(byId[id].y));
  const k = Math.sqrt((W*H)/Math.max(ids.length,1))*0.95;
  const REP = k*k*1.25;
  // 斥力 + 半径感知碰撞（O(n²)，节点数控制在 300 内）
  // 碰撞项按节点大小额外分离，防止大节点（根/类目）视觉堆叠
  const worldR = n => Math.max((TYPE_STYLE[n.t]||{r:8}).r, 6);
  for(let i=0;i<ids.length;i++){
    const a=byId[ids[i]];
    for(let j=i+1;j<ids.length;j++){
      const b=byId[ids[j]];
      let dx=a.x-b.x, dy=a.y-b.y;
      let d2=dx*dx+dy*dy;
      if(d2<1){d2=1;dx=Math.random()-.5;dy=Math.random()-.5;}
      const d=Math.sqrt(d2);
      let f=REP/d2;
      const minD=(worldR(a)+worldR(b))*1.7;
      if(d<minD) f+=(minD-d)*0.35; // 半径内额外推开，留出标签与连线空间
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
  // 向心力；根节点额外居中，始终留在视野中心不被挤出
  const cx=W/2,cy=H/2, rootId=nidRoot();
  ids.forEach(id=>{ const n=byId[id]; n.vx+=(cx-n.x)*0.003; n.vy+=(cy-n.y)*0.003; });
  // 层级径向约束：按 hier_level 维持「根→大类→子类目→实体」环带，避免力导向把层次冲成平铺
  const R1=catRingRadius(), R2=Math.max(250,Math.min(W,H)*0.36), R3=Math.max(320,Math.min(W,H)*0.46);
  ids.forEach(id=>{
    const n=byId[id], lv=n.p?.hier_level||0;
    if(n.t==='Perspective') return;
    let target=null;
    if(lv===1) target=R1;
    else if(n.t==='SubCategory') target=lv>=3?R2*1.16:R2;
    else if(lv>=3) target=R3;
    if(target!=null){
      const dx=n.x-cx, dy=n.y-cy, d=Math.sqrt(dx*dx+dy*dy)||1;
      const f=(target-d)*0.014;
      n.vx+=dx/d*f; n.vy+=dy/d*f;
    }
  });
  if(rootId&&byId[rootId]&&visible.has(rootId)){
    const r=byId[rootId]; r.vx+=(cx-r.x)*0.12; r.vy+=(cy-r.y)*0.12;
  }
  // 所有节点（含 11 类目）统一受力：类目不锁定位置，可被其他节点推开让路
  const t=performance.now()*0.00045;
  ids.forEach((id,i)=>{
    const n=byId[id];
    if(dragNode===id){n.vx=0;n.vy=0;return;}
    const ph=i*2.399963; // 黄金角，避免同相
    n.vx+=Math.sin(t+ph)*0.035;
    n.vy+=Math.cos(t*0.87+ph)*0.035;
    n.vx*=0.82; n.vy*=0.82;
    n.x+=n.vx*alpha; n.y+=n.vy*alpha;
  });
  alpha*=0.985;
  if(alpha<0.14) alpha=0.14; // 保底活动量，持续漂浮
}
function kick(){ if(!raf) raf=requestAnimationFrame(loop); }
function loop(){
  try{
    const now=performance.now();
    if(!FULL || now-lastFrameAt>=30){ // 全量模式 30fps 轻微呼吸，兼顾观感与 CPU
      lastFrameAt=now;
      tick(); draw();
    }
    raf=requestAnimationFrame(loop);
  }catch(e){
    raf=null;
    if(drawErrors++<3) console.warn('图谱渲染已自动恢复：',e);
    if(Number.isFinite(scale)&&scale>0){ scale=Math.max(.08,Math.min(3,scale)); }
    else { scale=1; tx=0; ty=0; }
    bake.key=null;
    kick();
  }
}

// ---------- 绘制 ----------
function bakeRadius(n,st){
  const major = n.t==='Root'?2.4:(n.t==='TopCategory'||n.t==='Perspective')?1.55:(n.t==='SubCategory'?1.3:.78);
  return Math.max(st.r*major, n.t==='Root'?52:(major>1?30:10));
}
// 节点世界半径：按屏幕最小尺寸兜底，缩小时根节点与图片节点仍清晰可点
function nodeRadius(n){
  const st=TYPE_STYLE[n.t]||{c:'#888',r:8,s:'circle'};
  const active = n.id===selectedId||n.id===hoverId;
  if(FULL){
    let r=bakeRadius(n,st);
    if(imgCache[n.id] && scale>=.35) r=Math.max(r,8/scale);
    if(active) r*=1.15;
    return Math.min(Math.max(r,1.2/scale),26/scale);
  }
  const minPx = n.t==='Root' ? 15 : (st.img ? 8 : 5);
  return Math.max(st.r*(n.id===focusId?1.3:1)*(active?1.15:1), minPx/scale);
}
function spatialRect(x0,y0,x1,y1){
  if(!spatial) return [];
  const out=[];
  for(let cx=Math.floor(x0/CELL);cx<=Math.floor(x1/CELL);cx++)
    for(let cy=Math.floor(y0/CELL);cy<=Math.floor(y1/CELL);cy++){
      const arr=spatial.get(cx+','+cy); if(arr) out.push(...arr);
    }
  return out;
}
function drawNode(n,st,tc,active){
  const id=n.id, r=nodeRadius(n);
  if(imgCache[id] && st.s==='circle'){
    const hasPhoto = !!(n.img && imgIndex[n.img]);
    const isLogo = !hasPhoto || n.t==='Brand';
    ctx.save();
    ctx.shadowColor=st.c; ctx.shadowBlur=(active?14:6);
    ctx.fillStyle=isLogo?tc.imgBg:tc.imgModelBg;
    ctx.beginPath();ctx.arc(n.x,n.y,r+2,0,Math.PI*2);ctx.fill();
    ctx.shadowBlur=0;
    ctx.beginPath();ctx.arc(n.x,n.y,r+2,0,Math.PI*2);ctx.clip();
    const im=imgCache[id], iw=im.width||1, ih=im.height||1, ratio=iw/ih;
    if(!hasPhoto || !isLogo || (ratio>0.85 && ratio<1.18)){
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
    if(imgCache[id] && st.s!=='circle'){
      const d=r*1.05;
      ctx.drawImage(imgCache[id],n.x-d/2,n.y-d/2,d,d);
    }
  }
  if(active){
    ctx.strokeStyle=theme==='dark'?'rgba(255,255,255,.9)':tc.labelHi;
    ctx.lineWidth=1.6/scale;
    ctx.beginPath();ctx.arc(n.x,n.y,r+5,0,Math.PI*2);ctx.stroke();
    if(id===selectedId){
      ctx.strokeStyle=st.c;ctx.lineWidth=1/scale;ctx.globalAlpha=.5;
      ctx.beginPath();ctx.arc(n.x,n.y,r+9+Math.sin(performance.now()*.004)*2,0,Math.PI*2);ctx.stroke();ctx.globalAlpha=1;
    }
  }
}
function drawFullVector(tc){
  const vx0=(-tx-120)/scale, vy0=(-ty-120)/scale;
  const vx1=(W-tx+120)/scale, vy1=(H-ty+120)/scale;
  // 视口裁剪 + 批量成一条路径
  ctx.strokeStyle=tc.edge; ctx.lineWidth=Math.max(.8/scale,.6);
  ctx.beginPath();
  G.edges.forEach(e=>{
    const a=byId[e.s],b=byId[e.t]; if(!a||!b) return;
    if(Math.max(a.x,b.x)<vx0||Math.min(a.x,b.x)>vx1||Math.max(a.y,b.y)<vy0||Math.min(a.y,b.y)>vy1) return;
    ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);
  });
  ctx.stroke();
  const ids=spatialRect(vx0,vy0,vx1,vy1);
  for(const id of ids){
    const n=byId[id]; if(!n||!visible.has(id)||!isFinite(n.x)||!isFinite(n.y)) continue;
    drawNode(n,TYPE_STYLE[n.t]||{c:'#888',r:8,s:'circle'},tc,id===selectedId||id===hoverId);
  }
}
function drawSparse(tc){
  ctx.globalAlpha = Math.min(1, Math.max(.4, scale*1.4));
  ctx.strokeStyle=tc.edge; ctx.lineWidth=0.8/scale;
  ctx.beginPath();
  G.edges.forEach(e=>{
    if(layoutMode!=='dynamic'&&e.r==='视角入口') return;
    if(!visible.has(e.s)||!visible.has(e.t)) return;
    const a=byId[e.s],b=byId[e.t]; if(!a||!b||a.x===undefined||b.x===undefined) return;
    ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);
  });
  ctx.stroke();
  ctx.globalAlpha = 1;
  for(const id of visible){
    const n=byId[id]; if(!n||n.x===undefined||!isFinite(n.x)||!isFinite(n.y)) continue;
    drawNode(n,TYPE_STYLE[n.t]||{c:'#888',r:8,s:'circle'},tc,id===selectedId||id===hoverId);
  }
}
function drawHighlight(tc){
  const id=selectedId||hoverId; if(!id||!byId[id]) return;
  const inc=[...(adj[id]?.in||[]),...(adj[id]?.out||[])];
  ctx.strokeStyle=tc.edgeHi; ctx.lineWidth=1.8/scale; ctx.globalAlpha=.9;
  ctx.beginPath();
  for(let i=0;i<inc.length&&i<700;i++){
    const e=inc[i],a=byId[e.s],b=byId[e.t]; if(!a||!b) continue;
    ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);
  }
  ctx.stroke();ctx.globalAlpha=1;
  // 选中/悬停节点置顶重绘，保证在线条之上可见
  [hoverId,selectedId].forEach(k=>{
    if(!k||!visible.has(k)||!byId[k]) return;
    const n=byId[k];
    drawNode(n,TYPE_STYLE[n.t]||{c:'#888',r:8,s:'circle'},tc,true);
  });
}
function draw(){
  const tc = THEME_CANVAS[theme];
  ctx.save();
  ctx.clearRect(0,0,W,H);
  // 全量模式轻微呼吸漂浮，无需逐节点力导向
  const br = FULL?Math.sin(performance.now()*0.00055)*1.4:0;
  const bs = FULL?Math.cos(performance.now()*0.00043)*1.0:0;
  ctx.translate(tx+br,ty+bs); ctx.scale(scale,scale);
  if(layoutMode!=='dynamic' && window.GraphLayouts){
    ctx.globalAlpha=FULL?.30:.70;
    window.GraphLayouts.drawGuides(layoutMode, layoutInfo(), ctx);
    ctx.globalAlpha=1;
  }
  if(FULL){
    if(scale<BAKE_SWITCH){
      ensureBake();
      if(bake.canvas) ctx.drawImage(bake.canvas,bake.x,bake.y,bake.w,bake.h);
      else drawFullVector(tc);
    }else drawFullVector(tc);
  }else drawSparse(tc);
  drawHighlight(tc);
  ctx.restore();
  drawLabels(tc);
  const zb=document.getElementById('zoom-badge'); if(zb) zb.textContent=Math.round(scale*100)+'%';
}
// 屏幕空间标签：字号随缩放平滑变化 + 碰撞剔除，杜绝堆叠；根节点优先显示
function drawLabels(tc){
  const fontPx = Math.min(15, Math.max(10, 9.5 + scale*2.2));
  const padX=6, padY=3, boxH=fontPx+padY*2+2;
  const cands=[];
  for(const id of visible){
    const n=byId[id]; if(!n||n.x===undefined||!isFinite(n.x)||!isFinite(n.y)||!n.n) continue;
    const sx=n.x*scale+tx, sy=n.y*scale+ty;
    const rs=nodeRadius(n)*scale;
    if(sx<-80||sx>W+80||sy<-40||sy>H+40) continue;
    const active=id===selectedId||id===hoverId;
    const isRoot=n.t==='Root';
    if(FULL && !active){
      // 全量全景分级 LOD：远景只标大类/子类目，放大后逐级显现实体标签
      if(scale<.22 && n.t!=='TopCategory' && n.t!='SubCategory' && n.t!=='Perspective' && id!==focusId) continue;
      if(scale<.5 && (n.t==='Model'||n.t==='KnowledgePoint'||n.t==='TestModel')) continue;
    }
    if(!active&&!isRoot&&n.t!=='TopCategory'&&id!==focusId){
      if(scale<.55&&(n.t==='Model'||n.t==='KnowledgePoint')) continue;
      if(scale<.42&&(n.t==='Standard'||n.t==='TestCase'||n.t==='Equipment')) continue;
    }
    let prio=20+(TYPE_STYLE[n.t]?.r||8);
    if(active) prio=100; else if(isRoot) prio=95; else if(n.t==='TopCategory') prio=90;
    else if(n.t==='Perspective') prio=88; else if(n.t==='SubCategory') prio=84; else if(id===focusId) prio=80;
    cands.push({n,sx,sy,rs,prio,active});
  }
  cands.sort((a,b)=>b.prio-a.prio);
  const top=cands.slice(0,FULL?500:800);
  const placed=[];
  ctx.save();
  ctx.textAlign='center'; ctx.textBaseline='middle';
  for(const c of top){
    const full=c.n.n||'';
    const label=full.length>14?full.slice(0,13)+'…':full;
    const big=c.active||c.n.t==='Root';
    ctx.font=`${big?fontPx+1:fontPx}px "Microsoft YaHei",sans-serif`;
    const tw=ctx.measureText(label).width;
    const bw=tw+padX*2, bh=boxH+(big?2:0);
    const bx=c.sx-bw/2, by=c.sy+c.rs+3;
    let hit=false;
    for(const p of placed){
      if(bx<p.x+p.w+3&&bx+bw+3>p.x&&by<p.y+p.h+2&&by+bh+2>p.y){hit=true;break;}
    }
    if(hit) continue;
    placed.push({x:bx,y:by,w:bw,h:bh});
    ctx.fillStyle=c.active?tc.labelHiBg:tc.labelBg;
    roundRect(ctx,bx,by,bw,bh,5);ctx.fill();
    ctx.fillStyle=big?tc.labelHi:tc.labelText;
    ctx.fillText(label,c.sx,by+bh/2+.5);
  }
  ctx.restore();
}
function roundRect(c,x,y,w,h,r){
  c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);
  c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath();
}
function drawShape(x,y,r,st,sc){
  // 发光 + 径向渐变，让节点有立体质感
  ctx.save();
  const glow = THEME_CANVAS[theme].glow;
  ctx.shadowColor=st.c; ctx.shadowBlur=glow?(r>=10?glow:1):0;
  const g=ctx.createRadialGradient(x-r*0.35,y-r*0.4,r*0.1,x,y,r);
  g.addColorStop(0,shade(st.c,.48)); g.addColorStop(0.3,st.c);
  g.addColorStop(1,shade(st.c,-0.18));
  ctx.fillStyle=g;
  ctx.strokeStyle=theme==='dark'?'rgba(255,255,255,.35)':shade(st.c,.4);
  ctx.lineWidth=1.2/sc;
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
  ctx.fillStyle=theme==='dark'?'rgba(255,255,255,.25)':'rgba(255,255,255,.35)';ctx.fill();
  ctx.restore();
}
// 颜色明暗调整
function shade(hex,amt){
  const n=parseInt(hex.slice(1),16);
  let r=(n>>16)&255,g=(n>>8)&255,b=n&255;
  const f=x=>Math.max(0,Math.min(255,Math.round(x+(amt>0?(255-x)*amt:x*amt))));
  return '#'+[f(r),f(g),f(b)].map(v=>v.toString(16).padStart(2,'0')).join('');
}
// ---------- 类别 SVG 图标：无实图节点按类型 / 品类 / 集团生成统一图形 ----------
const ICON_BG = {dark:'#f0f2f5', light:'#f6f3ec', color:'#f7f8fa'};
const ICON_GLYPHS = {
  Root:'<path d="M10 28h8M10 34h8M8 31h5"/><rect x="18" y="22" width="26" height="18" rx="4"/><path d="M28 40l-3 12h9l3-12"/><rect x="26" y="52" width="12" height="5" rx="1"/>',
  PartGroup:'<circle cx="32" cy="32" r="9"/><path d="M32 11v7M32 46v7M11 32h7M46 32h7M17 17l5 5M42 42l5 5M47 17l-5 5M22 42l-5 5"/>',
  Part:'<path d="M44 13a11 11 0 0 0-13 13L16 41a5 5 0 0 0 7 7l15-15a11 11 0 0 0 13-13l-7 7-7-7z"/>',
  Function:'<path d="M36 11L17 34h12l-3 19 20-24H34z"/>',
  Motion:'<path d="M18 32a14 14 0 0 1 24-10M46 32a14 14 0 0 1-24 10"/><path d="M42 14l3 8-8 2M22 50l-3-8 8-2"/>',
  Principle:'<path d="M32 13a12 12 0 0 0-7 22v6h14v-6a12 12 0 0 0-7-22z"/><path d="M26 47h12M28 52h8"/>',
  SafetyClass:'<path d="M32 11l16 6v15c0 11-7 17-16 20-9-3-16-9-16-20V17z"/><path d="M25 32l5 5 10-11"/>',
  PowerSource:'<rect x="14" y="22" width="32" height="22" rx="3"/><path d="M46 29h4v8h-4M24 22v-5h10v5"/><path d="M29 27l-5 8h6l-2 6 7-9h-6z"/>',
  UseDomain:'<circle cx="32" cy="32" r="16"/><circle cx="32" cy="32" r="8"/><circle cx="32" cy="32" r="2" fill="{{C}}"/>',
  Brand:'<path d="M32 13l5 11 12 1-9 8 3 12-11-6-11 6 3-12-9-8 12-1z"/>',
  Company:'<path d="M14 22L32 12l18 10"/><rect x="18" y="22" width="28" height="30" rx="2"/><text x="32" y="43" text-anchor="middle" font-size="13" font-weight="700" font-family="Microsoft YaHei,sans-serif" fill="{{C}}" stroke="none">{{ABBR}}</text>',
  Category:'<rect x="14" y="26" width="36" height="24" rx="3"/><path d="M24 26v-6h16v6M14 36h36M29 36h6"/>',
  Model:'<path d="M12 28h7M12 34h7M10 31h5"/><rect x="19" y="23" width="24" height="16" rx="3"/><path d="M28 39l-3 12h9l2-12"/>',
  Standard:'<path d="M18 12h20l8 8v32H18z"/><path d="M38 12v8h8M24 30h16M24 38h12M24 46h14"/>',
  TestItem:'<rect x="18" y="16" width="28" height="36" rx="3"/><path d="M26 12h12v8H26zM25 31l4 4 10-10"/>',
  TestModel:'<rect x="14" y="22" width="36" height="22" rx="3"/><path d="M20 22v-6h24v6M22 33h6M36 33h6M22 44v5M42 44v5"/>',
  TestCase:'<path d="M16 20l4 4 6-7M16 36l4 4 6-7M32 22h15M32 38h15"/>',
  FailureCase:'<path d="M32 13l20 35H12z"/><path d="M32 26v10M32 41v2"/>',
  Equipment:'<circle cx="32" cy="34" r="15"/><path d="M32 34l8-8M24 18h16"/><circle cx="32" cy="34" r="2" fill="{{C}}"/>',
  KnowledgePoint:'<path d="M32 20c-6-5-13-6-18-4v28c5-2 12-1 18 4 6-5 13-6 18-4V16c-5-2-12-1-18 4z"/><path d="M32 20v28"/>',
  KPDomain:'<path d="M15 20h12v30H15zM30 16h12v34H30zM44 24h6v26h-6z"/>',
  EqCategory:'<rect x="14" y="26" width="36" height="24" rx="3"/><path d="M24 26v-6h16v6M14 36h36M29 36h6"/>',
  Material:'<path d="M32 13L12 23l20 10 20-10zM12 33l20 10 20-10M12 43l20 10 20-10"/>',
  FailureMode:'<path d="M32 13a19 19 0 0 1 19 19M13 32a19 19 0 0 1 19-19"/><path d="M24 24l16 16M40 24L24 40"/><path d="M32 45v7"/>',
  TopCategory:'<rect x="12" y="12" width="18" height="18" rx="2"/><rect x="34" y="12" width="18" height="18" rx="2"/><rect x="12" y="34" width="18" height="18" rx="2"/><rect x="34" y="34" width="18" height="18" rx="2"/>',
  SubCategory:'<rect x="13" y="13" width="24" height="24" rx="2"/><rect x="27" y="27" width="24" height="24" rx="2"/>',
  ProductVariety:'<path d="M12 28h7M12 34h7M10 31h5"/><rect x="19" y="23" width="24" height="16" rx="3"/><path d="M28 39l-3 12h9l2-12"/>',
  Property:'<path d="M16 20h32M16 32h32M16 44h32"/><circle cx="26" cy="20" r="3" fill="{{C}}"/><circle cx="40" cy="32" r="3" fill="{{C}}"/><circle cx="22" cy="44" r="3" fill="{{C}}"/>',
  ControlFeature:'<path d="M20 16v32M32 16v32M44 16v32"/><path d="M14 26h12M26 40h12M38 22h12"/>',
  IndustrialBase:'<path d="M32 12c-8 0-14 6-14 14 0 10 14 25 14 25s14-15 14-25c0-8-6-14-14-14z"/><circle cx="32" cy="26" r="5"/>',
  Supplier:'<path d="M12 22h26v20H12zM38 28h7l6 7v7h-13z"/><circle cx="21" cy="45" r="4" fill="{{C}}"/><circle cx="45" cy="45" r="4" fill="{{C}}"/>',
  TestSolution:'<path d="M18 12h20l8 8v32H18z"/><path d="M38 12v8h8M24 33l5 5 10-11"/>',
  Clause:'<path d="M16 14h32v36H16z"/><path d="M22 24h20M22 32h20M22 40h13"/><circle cx="45" cy="40" r="3" fill="{{C}}"/>',
  ProcessStep:'<circle cx="16" cy="32" r="6"/><circle cx="48" cy="32" r="6"/><path d="M23 32h18M36 27l6 5-6 5"/>',
  Perspective:'<circle cx="32" cy="32" r="7"/><path d="M32 10v10M32 44v10M10 32h10M44 32h10M17 17l7 7M40 40l7 7M47 17l-7 7M24 40l-7 7"/>',
  PatentClue:'<path d="M18 14h20l8 8v28H18z"/><path d="M38 14v8h8M24 34h16M24 42h11"/><circle cx="42" cy="42" r="5"/>',
  PatentDirection:'<path d="M32 11l6 15 16 1-12 10 4 16-14-9-14 9 4-16-12-10 16-1z"/>',
  TalentRole:'<circle cx="32" cy="21" r="8"/><path d="M16 49c0-9 7-15 16-15s16 6 16 15"/><path d="M48 24h8M52 20v8"/>',
  TalentNote:'<path d="M18 12h20l8 8v32H18z"/><path d="M38 12v8h8M24 30h16M24 38h16M24 46h10"/>',
  DemandTier:'<path d="M14 14h36v8H14zM18 27h28v8H18zM22 40h20v8H22z"/>',
  SubBrand:'<path d="M32 12l5 11 12 1-9 8 3 12-11-6-11 6 3-12-9-8 12-1z"/><circle cx="32" cy="34" r="4" fill="{{C}}"/>',
  Accessory:'<path d="M22 16h20l-4 10v20H26V26z"/><path d="M26 40h12M28 22h8"/>',
  MeasuringTool:'<path d="M14 26h36v12H14zM22 26v6M30 26v9M38 26v6M46 26v9"/><path d="M32 38v12"/>',
  StructuralForm:'<rect x="14" y="16" width="36" height="12" rx="2"/><rect x="20" y="34" width="24" height="14" rx="2"/><path d="M24 28v6M40 28v6"/>',
  Transmission:'<circle cx="20" cy="32" r="8"/><circle cx="44" cy="32" r="8"/><path d="M20 24v16M44 24v16M28 32h8"/>',
  ProtectionStructure:'<path d="M16 20l16-8 16 8v16c0 10-7 16-16 20-9-4-16-10-16-20z"/><path d="M24 32l5 5 11-11"/>',
  ErgonomicFeature:'<path d="M24 16c-6 0-10 5-10 12v8c0 6 4 10 10 10h8c4 0 6-3 6-7v-8"/><path d="M40 22h8v18h-8"/>',
  HazardType:'<path d="M32 12l20 36H12z"/><path d="M32 24v11M32 40v2"/>',
  ProtectionReq:'<path d="M32 11l16 6v15c0 11-7 17-16 20-9-3-16-9-16-20V17z"/><path d="M25 32l5 5 10-11"/>',
  ManufacturingProcess:'<path d="M14 20h14l4 6h14v22H14z"/><path d="M22 34h16M22 41h10"/>',
  AssemblyProcess:'<path d="M20 14h24v10H20zM26 24v12M38 24v12M16 40h32v10H16z"/><path d="M32 34v6"/>',
  SurfaceProcess:'<rect x="16" y="20" width="32" height="24" rx="3"/><path d="M22 30l6 6 6-10 6 10 4-4"/>',
  OEMFactory:'<path d="M12 46V28l10 6V28l10 6V20h20v26z"/><path d="M44 20V12h-6v8M20 40h4M30 40h4M40 40h4"/>',
  SalesChannel:'<circle cx="16" cy="32" r="5"/><circle cx="48" cy="18" r="5"/><circle cx="48" cy="46" r="5"/><path d="M21 30l22-10M21 34l22 10"/>',
  WorkEnvironment:'<path d="M14 42V22h10v20M24 42V16h10v26M34 42V26h16v16M12 46h40"/>',
  OperationStep:'<circle cx="18" cy="18" r="6"/><circle cx="46" cy="46" r="6"/><path d="M18 24v14a8 8 0 0 0 8 8h14M40 40l6 6-6 6"/>',
  MaintenanceAction:'<path d="M42 14a11 11 0 0 0-13 13L16 40a5 5 0 0 0 7 7l13-13a11 11 0 0 0 13-13"/><path d="M20 50l-4 4M26 50l-4 4"/>',
  RepairPlan:'<path d="M16 18h20l8 8v20H16z"/><path d="M36 18v8h8M24 34l4 4 10-10"/>',
  ServiceLife:'<circle cx="32" cy="34" r="17"/><path d="M32 23v11l8 5M28 10h8"/>',
  CompetitorPair:'<path d="M32 12l10 10-10 10-10-10zM32 32l10 10-10 10-10-10z"/><path d="M22 22l20 20"/>'
};
// 11 个品类专属工具剪影
const CAT_GLYPHS = {
  '钻孔类':ICON_GLYPHS.Model,
  '切割类':'<circle cx="34" cy="35" r="13"/><path d="M13 20h16l7 9"/><circle cx="34" cy="35" r="3" fill="{{C}}"/>',
  '打磨抛光类':'<circle cx="32" cy="36" r="12"/><rect x="25" y="13" width="14" height="13" rx="2"/><path d="M20 47l-4 6M44 47l4 6"/>',
  '紧固类':'<path d="M22 14h20v7H22z"/><path d="M32 21v22M25 43h14M32 50v4"/>',
  '刨铣类':'<rect x="20" y="16" width="24" height="14" rx="3"/><path d="M27 30v14M37 30v14M22 44h20M32 44v8"/>',
  '园林类':'<path d="M47 15C28 15 17 24 17 38c0 6 4 10 10 10 14 0 23-11 20-33z"/><path d="M20 49l14-16"/>',
  '清洁类':'<path d="M18 43h28l-4-14H22z"/><path d="M28 29V17h12M18 43v7h28v-7M23 50v4M41 50v4"/>',
  '电池与充电':ICON_GLYPHS.PowerSource,
  '配件附件':'<path d="M24 15h16v12l-4 4v17H28V31l-4-4z"/><path d="M28 21h8M28 27h8"/>',
  '其他作业类':'<path d="M20 20l24 24M20 44L44 20"/><circle cx="32" cy="32" r="4"/>',
  '其他':ICON_GLYPHS.EqCategory
};
function companyAbbr(name){
  const s=String(name||'集团').trim();
  const m=s.match(/^[A-Za-z]{2,}/);
  if(m) return m[0].slice(0,3).toUpperCase();
  const cn=s.replace(/(集团|股份|有限公司|公司|实业|科技|控股|工具|电动)/g,'').trim();
  return (cn||s).slice(0,2);
}
function escXml(s){return String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
function iconFor(n){
  const key=(n.t||'?')+'|'+(n.t==='Category'||n.t==='Company'?n.n:'')+'|'+theme+'|'+(TYPE_STYLE[n.t]?.c||'');
  if(iconCache.has(key)) return iconCache.get(key);
  const st=TYPE_STYLE[n.t]||{c:'#94a3b8'};
  const ink=theme==='dark'?shade(st.c,-.12):shade(st.c,-.22);
  let glyph = n.t==='Category' ? (CAT_GLYPHS[n.n]||ICON_GLYPHS.Category) : (ICON_GLYPHS[n.t]||ICON_GLYPHS.Part);
  const abbr = n.t==='Company' ? escXml(companyAbbr(n.n)) : '';
  const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">`+
    `<circle cx="32" cy="32" r="31" fill="${ICON_BG[theme]}"/>`+
    `<circle cx="32" cy="32" r="29" fill="none" stroke="${st.c}" stroke-width="2" opacity=".45"/>`+
    `<g fill="none" stroke="{{C}}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">`+
    glyph.replace(/\{\{ABBR\}\}/g,abbr)+`</g></svg>`;
  const uri='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg.split('{{C}}').join(ink));
  iconCache.set(key,uri);
  return uri;
}
// 按需取图片 dataURI：命中分片则返回；未加载则触发分片 fetch 并返回 null（下次重试）
function getImgSrc(path){
  const meta = imgIndex[path];
  if(!meta) return path;                    // 索引外（兼容旧路径/无内嵌图）直接回退
  const shard = meta[0];
  if(shardCache[shard]) return shardCache[shard][path] || null;
  if(!shardLoading[shard]){
    shardLoading[shard]=true;
    const shardFile = 'shard_'+String(shard).padStart(2,'0')+'.json?v=20261224c';
    fetch('data/images/'+shardFile)
      .then(r=>r.json()).then(m=>{shardCache[shard]=m;kick();})
      .catch(()=>{shardCache[shard]={};}).finally(()=>{delete shardLoading[shard];});
  }
  return null;
}
function loadIcon(id,n){
  const im=new Image();
  im.onload=()=>{ imgCache[id]=im; delete imgCache['err_'+id]; kick(); };
  im.onerror=()=>{ imgCache['err_'+id]=true; };
  im.src=iconFor(n);                        // 60 类实体各有专属 SVG 图标
}
function loadImages(){
  // 全量模式下只按需加载视口附近的图片，避免一次性解码 1.6 万张实图
  const ids=FULL
    ? (scale<BAKE_SWITCH
        ? (selectedId?[selectedId]:[])
        : spatialRect((-tx-200)/scale,(-ty-200)/scale,(W-tx+200)/scale,(H-ty+200)/scale))
    : [...visible];
  for(const id of ids){
    const n=byId[id];
    if(!n || imgCache[id] || imgCache['err_'+id]) continue;
    const hasPhoto = !!(n.img && imgIndex[n.img]);
    if(hasPhoto){
      const src=getImgSrc(n.img);
      if(!src) continue;                    // 分片尚未就绪，下个周期再试
      const im=new Image();
      im.onload=()=>{imgCache[id]=im;kick();};
      im.onerror=()=>{ loadIcon(id,n); };    // 实图损坏时降级为类型 SVG 图标，绝不空白
      im.src=src;
    }else loadIcon(id,n);
  }
}
setInterval(loadImages,600);

// ---------- 坐标变换 ----------
function screenToWorld(sx,sy){ return {x:(sx-tx)/scale, y:(sy-ty)/scale}; }
function centerOn(id){
  const n=byId[id]; if(!n||n.x===undefined)return;
  tx=W/2-n.x*scale; ty=H/2-n.y*scale; kick();
}
function fitView(idsOverride){
  // onclick 会把 MouseEvent 当参数传入，非数组一律忽略，回退到可见节点
  const src=Array.isArray(idsOverride)?idsOverride:[...visible];
  const ids=src.filter(id=>byId[id]?.x!==undefined);
  if(!ids.length)return;
  let minx=1e9,miny=1e9,maxx=-1e9,maxy=-1e9;
  ids.forEach(id=>{const n=byId[id];minx=Math.min(minx,n.x);maxx=Math.max(maxx,n.x);
    miny=Math.min(miny,n.y);maxy=Math.max(maxy,n.y);});
  const w=maxx-minx||1,h=maxy-miny||1;
  scale=Math.min((W-200)/w,(H-160)/h,2.2); scale=Math.max(scale,FULL?.045:.15);
  tx=W/2-(minx+maxx)/2*scale; ty=H/2-(miny+maxy)/2*scale; kick();
}
// 初始取景：全量模式框住全部节点；精简模式框住根 + 13 大类
function fitCore(){
  if(FULL){ fitView(); return; }
  const rid=nidRoot();
  const ids=[rid,...TOP_CATS.map(n=>n.id)].filter(id=>id&&byId[id]?.x!==undefined);
  if(!ids.length){ fitView(); return; }
  let minx=1e9,miny=1e9,maxx=-1e9,maxy=-1e9;
  ids.forEach(id=>{const n=byId[id];minx=Math.min(minx,n.x);maxx=Math.max(maxx,n.x);
    miny=Math.min(miny,n.y);maxy=Math.max(maxy,n.y);});
  const w=maxx-minx||1,h=maxy-miny||1;
  scale=Math.min((W-240)/w,(H-190)/h,1.15); scale=Math.max(scale,.55);
  tx=W/2-(minx+maxx)/2*scale; ty=H/2-(miny+maxy)/2*scale; kick();
}
// 聚焦到某节点的整棵子树（全量可见前提下，用视口缩放实现「逐级下钻」）
function focusBranch(id){
  const n=byId[id]; if(!n) return;
  const ids=[id], stack=[id], seen=new Set([id]);
  while(stack.length){
    const cur=stack.pop();
    (treeChildren[cur]||[]).forEach(k=>{ if(!seen.has(k)){seen.add(k);ids.push(k);stack.push(k);} });
  }
  let minx=1e9,miny=1e9,maxx=-1e9,maxy=-1e9;
  ids.forEach(k=>{const m=byId[k]; if(!m||!isFinite(m.x))return;
    minx=Math.min(minx,m.x);maxx=Math.max(maxx,m.x);miny=Math.min(miny,m.y);maxy=Math.max(maxy,m.y);});
  if(ids.length<=1||minx>maxx){
    scale=Math.max(scale,.85); centerOn(id); return;
  }
  const w=maxx-minx+160,h=maxy-miny+140;
  scale=Math.max(.06,Math.min(1.6,Math.min((W-80)/w,(H-80)/h)));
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
  const ids=FULL?spatialNear(p.x,p.y,80/scale):[...visible];
  for(const id of ids){
    const n=byId[id]; if(!n||n.x===undefined||!visible.has(id)||!isFinite(n.x)||!isFinite(n.y))continue;
    const r=nodeRadius(n)+5/scale;
    const d=(n.x-p.x)**2+(n.y-p.y)**2;
    if(d<r*r && d<bd){bd=d;best=id;}
  }
  return best;
}
// ---------- 部门视角入口与探索路线 ----------
function buildPerspectiveBar(){
  const bar=document.getElementById('perspective-bar'); if(!bar) return;
  bar.innerHTML=`<span class="pb-label">部门视角</span>`+PERSPECTIVES.map(p=>
    `<button type="button" class="pb-btn${activePerspective===p.id?' active':''}" data-id="${p.id}" `+
    `title="${esc(p.p?.subtitle||'')}"><span class="pb-ico">${esc(p.p?.icon||'◎')}</span>${esc(p.n)}</button>`).join('');
  bar.querySelectorAll('.pb-btn').forEach(b=>b.onclick=()=>setPerspective(b.dataset.id));
}
function buildLensPanel(){
  const box=document.getElementById('lens-panel'); if(!box) return;
  const p=activePerspective?byId[activePerspective]:null;
  if(!p){ box.innerHTML=''; return; }
  const qs=(p.p?.questions||[]).map(s=>`<li>${esc(s)}</li>`).join('');
  const r=(p.p?.route_ids||[]).filter(id=>byId[id]);
  const route=r.map((id,i)=>
    `${i?'<span class="lr-sep">→</span>':''}<button class="lr-node" data-id="${id}" title="点此定位">${esc(byId[id].n)}</button>`).join('');
  box.innerHTML=`<div class="panel-h">${esc(p.p?.icon||'◎')} ${esc(p.n)} <span class="hint">${esc(p.p?.role||'')}视角</span></div>`+
    `<div class="lens-sub">${esc(p.p?.subtitle||'')}</div>`+
    `<div class="lens-sec">探索路线（点节点直达）</div><div class="lens-route">${route}</div>`+
    `<div class="lens-sec">带着这些问题往下挖</div><ul class="lens-q">${qs}</ul>`+
    `<button class="lens-go" id="btn-lens-route">↳ 沿路线逐层展开</button>`;
  box.querySelectorAll('.lr-node').forEach(b=>b.onclick=()=>jumpTo(b.dataset.id));
  const go=document.getElementById('btn-lens-route');
  if(go) go.onclick=()=>{
    r.forEach((id,i)=>setTimeout(()=>{ if(!visible.has(id)) drillDown(id,{focus:i===r.length-1}); },i*160));
    crumbHint=`已沿「${p.n}」路线展开 ${r.length} 个探索节点`;
    setTimeout(updateCrumb,300);
  };
}
function setPerspective(pid){
  if(!byId[pid]) return;
  activePerspective=pid;
  buildPerspectiveBar(); buildLensPanel(); resetView();
}

// ---------- 全景总览多形态布局 ----------
function layoutInfo(){
  return {ids:[...visible], byId, visible, TOP_CATS, perspectives:PERSPECTIVES, rootId:nidRoot(),
          treeChildren, treeCount, parentOf, size:{w:W,h:H},
          stroke:(THEME_CANVAS[theme]||{}).edgeHi||'rgba(217,167,88,.45)'};
}
function buildModeBar(){
  const bar=document.getElementById('mode-bar'); if(!bar) return;
  bar.innerHTML=`<span class="mb-label">显示形式</span>`+MODES.map(([id,label])=>
    `<button type="button" class="mb-btn${layoutMode===id?' active':''}" data-mode="${id}">${label}</button>`).join('');
  bar.querySelectorAll('.mb-btn').forEach(b=>b.onclick=()=>{
    layoutMode=b.dataset.mode;
    buildModeBar(); resetView();
    if(window.innerWidth<=820) closeSidebar();
  });
}
function applyLayout(mode){
  if(FULL){
    applyFullPositions(mode);
    fitView(); kick(); draw(); return;
  }
  if(mode==='dynamic'){
    seedPositions(); placeTopCats(); alpha=1; kick(); setTimeout(fitCore,60); return;
  }
  if(!window.GraphLayouts) return;
  const pos=window.GraphLayouts.compute(mode, layoutInfo());
  Object.keys(pos).forEach(id=>{
    const n=byId[id]; if(!n) return;
    n.x=pos[id].x; n.y=pos[id].y; n.vx=0; n.vy=0;
  });
  visible.forEach(id=>{ const n=byId[id]; if(n&&!pos[id]&&n.x===undefined){ n.x=0; n.y=0; } });
  alpha=0; kick(); draw(); setTimeout(fitView,40);
}
function relayoutIfStatic(){ if(!FULL && layoutMode!=='dynamic') applyLayout(layoutMode); }

function openSidebar(){ document.body.classList.remove('sidebar-collapsed'); document.body.classList.add('sidebar-open'); setTimeout(resize,60); }
function closeSidebar(){ document.body.classList.remove('sidebar-open'); setTimeout(resize,60); }
function toggleSidebar(){
  if(window.innerWidth<=820){
    if(document.body.classList.contains('sidebar-open')) closeSidebar(); else openSidebar();
  }else{
    document.body.classList.toggle('sidebar-collapsed');
    requestAnimationFrame(resize); setTimeout(resize,280);
  }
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
    if(id){ drillDown(id); }
  });
  c.addEventListener('dblclick',e=>{
    const r=c.getBoundingClientRect(), sx=e.clientX-r.left, sy=e.clientY-r.top;
    const id=hitTest(sx,sy);
    if(id){ selectedId=id; expandNeighbors(); select(id); }
  });
  c.addEventListener('contextmenu',e=>{e.preventDefault();
    const r=c.getBoundingClientRect(); const id=hitTest(e.clientX-r.left,e.clientY-r.top);
    if(id) collapseNode(id);
  });

  // 手机触控：单指拖节点/平移、双指捏合缩放、轻点下钻、双击展开邻居、长按收起分支
  let touchState={};
  c.addEventListener('touchstart',e=>{
    e.preventDefault();
    const ts=e.touches, r=c.getBoundingClientRect();
    if(ts.length===1){
      const sx=ts[0].clientX-r.left, sy=ts[0].clientY-r.top, id=hitTest(sx,sy);
      touchState={mode:'one',x:ts[0].clientX,y:ts[0].clientY,t:Date.now(),moved:0,id};
      if(id){ dragNode=id; byId[id].fx=true; }
      else panning=true;
      touchState.longPress=setTimeout(()=>{ if(touchState.moved<12&&id){ collapseNode(id); touchState.longPress=null; } },550);
    }else if(ts.length===2){
      clearTimeout(touchState.longPress);
      if(dragNode){byId[dragNode].fx=false;dragNode=null;} panning=false;
      touchState={mode:'two',dist:Math.hypot(ts[0].clientX-ts[1].clientX,ts[0].clientY-ts[1].clientY),
                  cx:(ts[0].clientX+ts[1].clientX)/2,cy:(ts[0].clientY+ts[1].clientY)/2};
    }
    kick();
  },{passive:false});
  c.addEventListener('touchmove',e=>{
    e.preventDefault();
    const ts=e.touches, r=c.getBoundingClientRect();
    if(ts.length===1 && touchState.mode==='one'){
      const dx=ts[0].clientX-touchState.x, dy=ts[0].clientY-touchState.y;
      touchState.moved+=Math.hypot(dx,dy);
      if(touchState.moved>12) clearTimeout(touchState.longPress);
      if(dragNode){
        const p=screenToWorld(ts[0].clientX-r.left,ts[0].clientY-r.top);
        byId[dragNode].x=p.x; byId[dragNode].y=p.y;
      }else if(panning){ tx+=dx; ty+=dy; }
      touchState.x=ts[0].clientX; touchState.y=ts[0].clientY; kick();
    }else if(ts.length===2 && touchState.mode==='two'){
      const d=Math.hypot(ts[0].clientX-ts[1].clientX,ts[0].clientY-ts[1].clientY);
      const cx=(ts[0].clientX+ts[1].clientX)/2, cy=(ts[0].clientY+ts[1].clientY)/2;
      if(touchState.dist>0) zoomAt(d/touchState.dist,cx-r.left,cy-r.top);
      tx+=cx-touchState.cx; ty+=cy-touchState.cy;
      touchState.dist=d; touchState.cx=cx; touchState.cy=cy; kick();
    }
  },{passive:false});
  c.addEventListener('touchend',e=>{
    clearTimeout(touchState.longPress);
    if(dragNode){byId[dragNode].fx=false;dragNode=null;} panning=false;
    if(touchState.mode==='one' && touchState.moved<12 && Date.now()-touchState.t<300){
      const id=touchState.id;
      if(id){ selectedId=id; drillDown(id); }
    }
    touchState={mode:'none'};
  },{passive:false});

  document.getElementById('btn-sidebar').onclick=toggleSidebar;
  document.getElementById('btn-sidebar-open').onclick=toggleSidebar;
  document.getElementById('sidebar-mask').onclick=closeSidebar;
  const te=document.getElementById('tree-expand'), tc=document.getElementById('tree-collapse');
  if(te) te.onclick=()=>{ treeOpen=new Set(G.nodes.filter(n=>n.t==='Root'||n.t==='TopCategory'||n.t==='SubCategory').map(n=>n.id)); buildTree(); };
  if(tc) tc.onclick=()=>{ treeOpen=new Set([nidRoot()]); buildTree(); };
  document.getElementById('btn-fullscreen').onclick=()=>{
    if(!document.fullscreenElement) document.documentElement.requestFullscreen?.().catch(()=>{});
    else document.exitFullscreen?.().catch(()=>{});
  };
  document.addEventListener('fullscreenchange',()=>{
    document.getElementById('btn-fullscreen').textContent =
      document.fullscreenElement ? '⛶ 退出全屏' : '⛶ 全屏';
    setTimeout(resize,60);
  });
  document.querySelectorAll('.theme-switch button').forEach(b=>{
    b.onclick=()=>applyTheme(b.dataset.theme);
  });
  document.getElementById('btn-reset').onclick=resetView;
  document.getElementById('btn-expand-all').onclick=expandAll;
  document.getElementById('btn-fit').onclick=fitView;
  document.getElementById('zin').onclick=()=>zoomAt(1.25,W/2,H/2);
  document.getElementById('zout').onclick=()=>zoomAt(1/1.25,W/2,H/2);
  document.getElementById('zfit').onclick=fitView;
  document.getElementById('zroot').onclick=()=>{
    const rid=nidRoot(); if(!rid) return;
    if(!visible.has(rid)){ visible.add(rid); seedPositions(); }
    focusId=rid; centerOn(rid); kick();
  };
  document.getElementById('detail-close').onclick=()=>{
    document.getElementById('detail').classList.add('hidden');selectedId=null;kick();
  };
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
      const hits=G.nodes.filter(n=>(n.n && n.n.toLowerCase().includes(q)) ||
        (n.p && n.p.code && String(n.p.code).toLowerCase().includes(q)))
        .sort((a,b)=>{
          const la=a.n.toLowerCase(), lb=b.n.toLowerCase();
          const score=s=>s===q?0:(s.startsWith(q)?1:(s.length<=16?2:3));
          return score(la)-score(lb) || la.length-lb.length;
        }).slice(0,40);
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
function pathToRoot(id){
  const rid=nidRoot(), path=[id], seen=new Set([id]);
  let cur=id;
  // 单父规范层级树：沿「层级」入边逐级回溯即可，无歧义、无重述
  for(let step=0; step<10 && cur!==rid; step++){
    const pe=(adj[cur]?.in||[]).find(e=>e.r===HIER_REL && !seen.has(e.s));
    if(!pe) break;
    path.unshift(pe.s); seen.add(pe.s); cur=pe.s;
  }
  if(path[0]!==rid) path.unshift(rid);
  return path;
}
function jumpTo(id){
  treePath=pathToRoot(id);
  if(FULL){
    focusId=id;
    if((treeChildren[id]||[]).length) focusBranch(id);
    else { scale=Math.max(scale,.72); centerOn(id); }
  }else expandNode(id,{focus:true});
  crumbHint='已定位到搜索结果 · 全量节点仍铺开';
  select(id); focusId=id; if(!FULL) centerOn(id); kick(); updateCrumb();
}
function esc(s){return String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}

// ---------- 属性面板 ----------
function select(id){
  selectedId=id; kick();
  const n=byId[id]; if(!n)return;
  const d=document.getElementById('detail');
  d.classList.remove('hidden');
  const lv=n.p?.hier_level;
  document.getElementById('detail-type').textContent=
    (TYPE_LABEL[n.t]||n.t) + (lv!=null && n.t!=='Perspective' ? ` · 第 ${lv} 级` : '');
  document.getElementById('detail-name').textContent=n.n||'';
  const imgBox=document.getElementById('detail-img');
  // 图标先行：先显示类型 SVG 图标，实图分片就绪或加载失败都能稳定呈现，绝不空白
  const showIcon=()=>{
    if(imgBox.dataset.node===id+'|icon') return;
    imgBox.dataset.node=id+'|icon';
    imgBox.classList.add('icon-mode');
    imgBox.innerHTML=`<img src="${iconFor(n)}" alt="${esc(TYPE_LABEL[n.t]||n.t)}">`;
    imgBox.style.display='block';
  };
  showIcon();
  if(n.img && imgIndex[n.img]){
    const showPhoto=()=>{
      if(imgBox.dataset.node===id+'|photo') return true;
      const src=getImgSrc(n.img); if(!src) return false;
      imgBox.dataset.node=id+'|photo';
      imgBox.classList.remove('icon-mode');
      imgBox.innerHTML='<img src="'+src+'">';
      const el=imgBox.querySelector('img');
      if(el) el.onerror=showIcon;   // 实图损坏立即回退类型图标
      imgBox.style.display='block';
      return true;
    };
    if(!showPhoto()){
      let tries=0; const t=setInterval(()=>{
        if(imgBox.dataset.node!==id+'|icon'&&imgBox.dataset.node!==id+'|photo'){clearInterval(t);return;}
        if(showPhoto()||++tries>40) clearInterval(t);
      },250);
    }
  }
  document.getElementById('detail-desc').textContent=n.d||'';
  // 属性
  const SKIP_PROPS=new Set(['entry_ids','route_ids','questions','route','order']);
  const props=Object.entries(n.p||{}).filter(([k,v])=>!SKIP_PROPS.has(k)&&v!==''&&v!=null&&v!==0&&!(Array.isArray(v)&&!v.length));
  document.getElementById('detail-props').innerHTML = props.length
    ? props.map(([k,v])=>`<div class="prop-row"><span class="prop-k">${esc(propLabel(k))}</span><span class="prop-v">${esc(String(propValue(k,v)).slice(0,120))}</span></div>`).join('')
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
  try{ history.replaceState(null,'','#node='+encodeURIComponent(id)); }catch(e){}
  const drill=document.getElementById('detail-drill');
  if(drill){
    const capBefore=treeCapped;
    const off=drillOffset[id]||0;
    const next=hierarchyChildren(id,off);
    treeCapped=capBefore; // 保留「叠加邻居」时的未显示计数
    const allKids=(treeChildren[id]||[]).length+(adj[id]?.out||[]).filter(e=>e.r==='视角入口').length;
    const left=Math.max(0,allKids-off);
    const sem=(adj[id]?.out||[]).filter(e=>e.r!==HIER_REL&&e.r!=='视角入口').length+
              (adj[id]?.in||[]).filter(e=>e.r!==HIER_REL).length;
    if(left){
      drill.textContent=off?`↳ 展开更多（本批 ${next.length} 项，余 ${left-next.length}）`:`↳ 展开下一级（${left} 项）`;
      drill.disabled=false;
      drill.onclick=()=>drillDown(id);
    }else if(sem){
      drill.textContent=off
        ? `✓ 下一级已全部展开（${allKids} 项）· 展开关联（${sem} 条）`
        : `↳ 层级已到末级 · 展开关联（${sem} 条）`;
      drill.disabled=false;
      drill.onclick=()=>expandNeighbors();
    }else{
      drill.textContent=off ? `✓ 下一级已全部展开（${allKids} 项）` : '● 已是末级，无更细分支';
      drill.disabled=true;
      drill.onclick=null;
    }
  }
  const copy=document.getElementById('detail-copy');
  if(copy) copy.onclick=()=>{
    const url=location.href;
    const done=()=>{ copy.title='已复制定位链接'; setTimeout(()=>{copy.title='复制当前节点定位链接';},1500); };
    if(navigator.clipboard&&navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done).catch(()=>{});
    else { const ta=document.createElement('textarea'); ta.value=url; document.body.appendChild(ta); ta.select();
      try{ document.execCommand('copy'); done(); }catch(e){} ta.remove(); }
  };
}
function propValue(k,v){
  if(k==='path'){
    // 仅显示文件名，不把本机绝对路径暴露到线上页面
    try{ return decodeURIComponent(String(v)).split(/[\\/]/).pop(); }
    catch(e){ return String(v).split(/[\\/]/).pop(); }
  }
  return v;
}
function propLabel(k){
  const m={b:'品牌',be:'品牌英文',brand:'品牌',t:'类型',c:'品类',c1:'大类',p:'动力',m:'型号',id:'编号',n:'名称',
    v:'电压',voltage:'电压',w:'功率',power:'功率',tq:'扭矩',torque:'扭矩',rpm:'转速',bpm:'冲击频率',
    kg:'重量',weight:'重量',ah:'电池容量',bv:'电池电压',battery:'电池',capacity:'容量',
    s:'规格',specs:'规格',u:'链接',url:'链接',en:'英文名',type:'品牌类型',count:'型号数',company:'公司',group:'集团',
    year:'年份',status:'状态',cat:'标准分类',doc_name:'文档标题',doc_count:'文档份数',pages:'页数',
    format:'格式',path:'文件',code:'编号',test_type:'测试类型',std:'适用标准',std_version:'标准版次',
    tool_type:'工具类型',judge_rule:'判定规则',test_steps:'试验步骤',env_condition:'环境条件',
    sample_require:'样品要求',notes:'备注',effective_date:'生效日期',level:'等级',source_id:'来源编号',
    equipment:'设备',product:'产品类别',category:'类别',range:'量程',accuracy:'精度',standard:'依据标准',
    model:'型号',item:'项目',cause:'原因',avoid:'规避',dept:'部门',sev:'严重度',date:'日期',
    basis:'依据',difficulty:'难度',verify:'核验',source:'来源',outline_count:'大纲条数',
    stock:'股票代码',parts:'供应部件',location:'所在地',hq:'总部',
    revenue_2025:'2025营收',share_2025:'2025份额',kind:'基地类型',
    website:'官网',mall:'官方商城',intro:'品牌简介',external_calib:'外校',
    calib_notice:'外校通知单',calib_month:'外校月份',judgement:'判定规则',
    required_equipment:'所需设备',not_applicable:'不适用说明',
    clause:'条款',limit:'限值',scope:'适用范围',step:'步骤序号',name:'名称',
    scene:'典型场景',manufacturers:'代表制造商',note:'说明',
    role:'适用部门',subtitle:'视角说明',hier_level:'层级',hier_top:'所属大类',hier_parent:'上级节点',
    alias:'别名',patent:'公开专利号',source:'来源'};
  return m[k]||k;
}

// ---------- 主题与侧栏 ----------
function loadTheme(){
  try{ const t=localStorage.getItem('ptm-theme'); if(t&&PALETTES[t]) return t; }catch(e){}
  return 'dark';
}
function applyTheme(name){
  if(!PALETTES[name]) name='dark';
  theme=name;
  document.documentElement.dataset.theme=name;
  for(const t in TYPE_STYLE) TYPE_STYLE[t].c=PALETTES[name][t]||PALETTES.dark[t]||'#888';
  document.querySelectorAll('.theme-switch button').forEach(b=>
    b.classList.toggle('active',b.dataset.theme===name));
  try{ localStorage.setItem('ptm-theme',name); }catch(e){}
  // 清掉 SVG 图标缓存，按新主题重新生成（真实照片/logo 不动）
  iconCache.clear(); bake.key=null;
  Object.keys(imgCache).forEach(k=>{
    if(!k.startsWith('err_')){
      const n=byId[k];
      if(n && !(n.img && imgIndex[n.img])) delete imgCache[k];
    }
  });
  if(G.meta){ buildTree(); buildLegend(); buildMiniStats(false); }
  draw(); loadImages();
}
function animateNumber(el,target,dur=1200){
  if(!el) return;
  const from=+(el.dataset.val||0);
  el.dataset.val=target;
  const start=performance.now();
  function step(now){
    const p=Math.min(1,(now-start)/dur);
    const e=1-Math.pow(1-p,3);
    el.textContent=Math.round(from+(target-from)*e).toLocaleString('en-US');
    if(p<1) requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}
const MINI_TYPES=[['Model','型号'],['Standard','标准'],['KnowledgePoint','知识点'],['Part','零部件']];
function buildMiniStats(anim=true){
  const box=document.getElementById('mini-stats');
  box.innerHTML=MINI_TYPES.map(([t,label])=>
    `<div class="mini-stat" data-type="${t}"><span class="dot" style="background:${TYPE_STYLE[t].c}"></span>`+
    `<span>${label}</span><b>${(G.meta.types[t]||0).toLocaleString('en-US')}</b></div>`).join('');
  if(anim) box.querySelectorAll('.mini-stat').forEach((el,i)=>{
    const b=el.querySelector('b'), t=el.dataset.type;
    animateNumber(b,G.meta.types[t]||0,900+i*120);
  });
}
function shapeSvg(type,color){
  const c=color;
  if(type==='star') return `<svg class="legend-shape" viewBox="0 0 14 14"><path d="M7 0.6 L8.6 4.8 L13 5.1 L9.6 7.8 L10.7 12.2 L7 9.8 L3.3 12.2 L4.4 7.8 L1 5.1 L5.4 4.8 Z" fill="${c}"/></svg>`;
  if(type==='diamond') return `<svg class="legend-shape" viewBox="0 0 14 14"><path d="M7 1 L13 7 L7 13 L1 7 Z" fill="${c}"/></svg>`;
  return `<svg class="legend-shape" viewBox="0 0 14 14"><circle cx="7" cy="7" r="5.5" fill="${c}"/></svg>`;
}
// ---------- 左侧知识树（唯一层级树，替代平铺类型按钮） ----------
function renderTreeNode(id, depth){
  const n=byId[id]; if(!n) return '';
  const kids=treeChildren[id]||[];
  const open=treeOpen.has(id);
  const isCat=n.t==='Root'||n.t==='TopCategory'||n.t==='SubCategory';
  const cnt=isCat?Math.max(0,(treeCount[id]||1)-1):1;
  const color=(TYPE_STYLE[n.t]||{}).c||'#94a3b8';
  const lim=depth>=3?80:kids.length;
  let html=`<div class="tr-row${n.id===selectedId?' sel':''}" data-id="${id}" data-depth="${depth}" `+
    `style="padding-left:${6+depth*13}px" title="${esc(n.n)} · ${cnt.toLocaleString('en-US')} 个下级节点">`+
    `<span class="tr-caret${kids.length?'':' empty'}${open?' open':''}" data-toggle="${id}">${kids.length?(open?'▾':'▸'):'·'}</span>`+
    `<img class="tr-ico" src="${iconFor(n)}" alt="" style="border-color:${color}">`+
    `<span class="tr-name">${esc(n.n)}</span>`+
    `<span class="tr-cnt">${cnt.toLocaleString('en-US')}</span></div>`;
  if(open&&kids.length){
    html+=kids.slice(0,lim).map(k=>renderTreeNode(k,depth+1)).join('');
    if(kids.length>lim) html+=`<div class="tr-more" style="padding-left:${6+(depth+1)*13}px">… 另有 ${kids.length-lim} 项，点画布「展开下一级」查看</div>`;
  }
  return html;
}
function buildTree(){
  const box=document.getElementById('tree-box'); if(!box||!nidRoot()) return;
  box.innerHTML=renderTreeNode(nidRoot(),0);
  box.querySelectorAll('.tr-caret').forEach(el=>el.onclick=e=>{
    e.stopPropagation(); const id=el.dataset.toggle;
    if(treeOpen.has(id)) treeOpen.delete(id); else treeOpen.add(id);
    buildTree();
  });
  box.querySelectorAll('.tr-row').forEach(el=>el.onclick=()=>{
    const id=el.dataset.id;
    treeOpen.add(id);
    drillDown(id,{focus:true});
    box.querySelectorAll('.tr-row.sel').forEach(s=>s.classList.remove('sel'));
    el.classList.add('sel');
    if(window.innerWidth<=820) closeSidebar();
  });
}
function focusType(t){
  const ids=G.nodes.filter(n=>n.t===t).slice(0,20);
  visible=new Set([nidRoot(),...TOP_CATS.map(n=>n.id),...ids.map(n=>n.id)].filter(Boolean));
  seedPositions(); alpha=1;kick(); setTimeout(fitView,300);
}
function buildLegend(){
  const box=document.getElementById('legend');
  const tc=THEME_CANVAS[theme];
  const shapes=[
    ['star',TYPE_STYLE.Root.c,'星形：根节点「电动工具」'],
    ['diamond',TYPE_STYLE.Function.c,'菱形：功能 / 顶层类目 / 材料 / 设备类别 / 产业基地 / 流程步骤'],
    ['circle',TYPE_STYLE.Brand.c,'圆形：其余实体，内嵌类别 SVG 图标；品牌与型号显示实图']
  ];
  const colors=[
    [TYPE_STYLE.Part.c,'橙系：零部件系统 / 部件 / 供应商'],
    [TYPE_STYLE.Function.c,'青系：功能 / 运动方式'],
    [TYPE_STYLE.Principle.c,'紫系：技术原理 / 标准'],
    [TYPE_STYLE.Model.c,'蓝系：品牌 / 型号 / 集团'],
    [TYPE_STYLE.TestItem.c,'绿系：测试项目 / 用例 / 设备'],
    [TYPE_STYLE.KnowledgePoint.c,'粉系：知识点 / 防护等级'],
    [TYPE_STYLE.FailureMode.c,'红系：典型失效模式 / 失效案例']
  ];
  const item=(html,text)=>`<div class="legend-item">${html}<span>${text}</span></div>`;
  box.innerHTML =
    `<div class="legend-title">节点形状</div>`+
    shapes.map(s=>item(shapeSvg(s[0],s[1]),s[2])).join('')+
    `<div class="legend-title">节点颜色（按类别）</div>`+
    colors.map(c=>item(`<span class="legend-shape" style="border-radius:50%;background:${c[0]}"></span>`,c[1])).join('')+
    `<div class="legend-title">连线与标签</div>`+
    item(`<span class="legend-line"></span>`,'细线：实体间关系')+
    item(`<span class="legend-line dim" style="border-color:${tc.edgeHi}"></span>`,'高亮线：悬停 / 选中节点的关系')+
    item(`<span class="legend-shape" style="border-radius:4px;background:${tc.labelBg};border:1px solid ${tc.edgeHi}"></span>`,
         '标签：随缩放动态调整，自动避让防重叠');
}

init();
})();
