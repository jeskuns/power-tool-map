# -*- coding: utf-8 -*-
"""电动工具知识图谱构建脚本
数据源：电动工具知识库下六库 + 联网核对的技术知识层
产出：data/graph.json  { meta, nodes, edges }
节点 id 稳定：type:md5(key)[:10]
"""
import json, os, re, glob, hashlib
from collections import Counter, defaultdict

ROOT = r'c:\Users\Administrator\Documents\lifeOS\数字化\电动工具知识库'
# 产出到本脚本所在的正式项目目录（company/power-tool-map），不是老拷贝目录
OUT  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(OUT, 'data')
os.makedirs(DATA, exist_ok=True)

nodes = {}
edges = []
def nid(t, key):
    return t + ':' + hashlib.md5(str(key).encode('utf-8')).hexdigest()[:10]

def add_node(id, type, name, cat='', desc='', props=None, img=''):
    if id in nodes: return id
    nodes[id] = dict(id=id, t=type, n=name, c=cat, d=desc,
                     p=props or {}, img=img)
    return id

def add_edge(s, r, t):
    if s and t and s != t:
        edges.append(dict(s=s, r=r, t=t))

def loadjs(relpath, key):
    s = open(os.path.join(ROOT, relpath), encoding='utf-8').read()
    m = re.search(r'window\.KB\.' + key + r'\s*=\s*', s)
    i = s.find('{', m.end()) if m else s.find('{')
    return json.JSONDecoder().raw_decode(s[i:])[0]

# 知识点领域代码 -> 中文名称（依据各领域代表知识点归纳）
DOMAIN_LABEL = {
    'A1':'安规·适用范围','A2':'安规·铭牌与标识','A3':'安规·绝缘与防护等级',
    'A4':'安规·发热试验','A5':'安规·泄漏电流','A6':'安规·接地与电阻',
    'A7':'安规·起动','A8':'安规·潮湿试验','A9':'安规·防护罩与机械危险',
    'A10':'安规·爬电距离与电气间隙','A11':'安规·开关与耐久','A12':'安规·耐热球压',
    'E1':'EMC·试验基础','E2':'EMC·骚扰功率','E3':'EMC·辐射发射',
    'E4':'EMC·谐波','E5':'EMC·静电放电ESD','E6':'EMC·传导抗扰CS',
    'E7':'EMC·电快速瞬变EFT','E8':'EMC·整改与诊断','E9':'EMC·标准适用与分组',
    'R1':'可靠性·指标定义','R2':'可靠性·耐久试验','R3':'可靠性·负载与功率',
    'R4':'可靠性·粉尘与IP防护','R5':'可靠性·温升环境','R6':'可靠性·MTBF/MTTFF',
    'R7':'可靠性·耐久判定','R8':'可靠性·测试设备量程',
}
def domain_name(code):
    return DOMAIN_LABEL.get(code, code)

# ---------------------------------------------------------------- 1. 技术知识层
# 依据：GB/T 3883 系列、GB/T 2900.28 电工术语电动工具、科普中国/百科资料联网核对
CATS = {
    '外壳与结构': ['外壳', '手柄', '防护罩', '机壳'],
    '动力系统': ['单相串激电机', '永磁直流电机', '无刷电机', '三相异步电机',
               '锂电池包', '充电器', '电池管理系统BMS', '电源线', '插头'],
    '传动系统': ['齿轮箱', '行星齿轮', '传动轴', '软轴', '皮带轮', '联轴器'],
    '控制系统': ['电源开关', '正反转开关', '调速开关', '开关', '电子控制器', '无线电干扰抑制器', '刹车', '电容'],
    '工作头与附件': ['钻头', '锯片', '砂轮', '丝锥', '套筒', '夹头', '磨头', '抛轮'],
}
# 动力系统补充线缆类部件（失效案例提取出的「电缆」也归入此系统）
CATS['动力系统'] = CATS['动力系统'] + ['电缆']
PART_DESC = {
    '单相串激电机':'转速高、体积小、起动力矩大，交直流两用，电动工具最常用电机',
    '永磁直流电机':'结构简单、效率高、机械特性硬，多用于充电式工具',
    '无刷电机':'无碳刷，寿命长、效率高（可达85%以上），无刷化是发展方向',
    '三相异步电机':'结构简单、运行可靠，多用于大功率及可移式电动工具',
    '锂电池包':'可充电动力源，电压平台常见12V/18V/20V/40V，容量以Ah计',
    '电池管理系统BMS':'实现充放电保护、电量显示、均衡管理的电子系统',
    '齿轮箱':'传递能量、减速并改变运动方向，齿轮模数多在0.6~1.5mm',
    '行星齿轮':'紧凑型高减速比传动，广泛用于冲击扳手与电钻',
    '无线电干扰抑制器':'抑制单相串激/交直流两用工具对电视与无线电的干扰',
    '夹头':'夹持钻头等工作头的部件，常见快速夹头与钥匙夹头',
    '开关':'控制工具电源通断的部件，需满足耐久与防误启动要求',
    '电容':'用于抑制无线电干扰、启动/运行移相的元件',
    '电缆':'连接电源与工具的供电线缆，需满足耐弯曲与机械强度要求',
}
# 功能 -> 运动方式
FUNCS = {
    '钻孔':['旋转'], '冲击钻孔':['旋转','冲击','复合运动'], '锤击凿孔':['冲击','往复'],
    '切割':['往复','旋转'], '打磨':['旋转','振动'], '抛光':['旋转'],
    '紧固':['旋转','冲击'], '刨削':['旋转'], '园林养护':['旋转','往复'],
    '吸尘清洁':['旋转'], '搅拌':['旋转'], '振动压实':['振动'],
}
MOTIONS = ['旋转','往复','冲击','振动','复合运动']
PRINCIPLES = {
    '电磁驱动原理':'电动机将电能转化为机械能，利用电磁感应产生旋转力矩驱动工作头',
    '齿轮传动原理':'多级齿轮箱进行转速转换和扭矩放大，满足不同作业需求',
    '冲击能量原理':'冲击钻/电锤通过飞轮储能或活塞机构产生高频锤击，实现脆性材料破碎',
    '电子调速原理':'通过可控硅(PWM)调节输入电压，实现无级变速与转速/扭矩控制',
    '电池管理原理':'锂电池包通过BMS实现充放电保护、电量显示和均衡管理',
    '安全控制原理':'采用双重绝缘设计、瞬时制动电路防止意外启动；Ⅰ类接地、Ⅱ类双重绝缘、Ⅲ类特低电压',
    '冷却散热原理':'内置风扇产生气流，通过机壳散热片强制风冷降温',
    '振动抑制原理':'通过平衡块、减震材料降低作业时的有害振动',
}
SAFETY = {
    'Ⅰ类工具':'防电击保护依靠基本绝缘+易触及导电部分接地；金属外壳较多',
    'Ⅱ类工具':'采用双重绝缘或加强绝缘，无接地，电压大于50V',
    'Ⅲ类工具':'采用安全特低电压(SELV)供电，由安全隔离变压器取得',
}
POWERS = {'交流供电':'有线工具，单相/三相工频或中频电源',
          '充电式(锂电)':'无线工具，锂电池包供电，便携性与续航依赖电池技术',
          '直流供电':'低压直流供电'}
CATE_USE = {
    '金属切削':'型材切割机、钢管锯、电剪刀', '砂磨':'砂轮机、角磨机、电磨、砂光机、打蜡机',
    '装配':'螺丝刀、电扳手、电铆枪', '建筑道路':'振动器、搅拌器、电锤、开槽机',
    '矿山':'凿岩机、煤电钻', '园林':'修枝机、割草机、绿篱机、微耕机',
    '木工':'木工电钻、电木铣、电圆锯、电刨', '家用DIY':'轻型通用工具',
}

# 建技术知识节点
for g, parts in CATS.items():
    gid = add_node(nid('pgroup', g), 'PartGroup', g, '零部件系统', '电动工具六大组成系统之一')
    add_node(nid('root','tool'), 'Root', '电动工具', '根', '以电动机或电磁铁为动力，通过传动机构驱动工作头的机械化工具')
    for pn in parts:
        pid = add_node(nid('part', pn), 'Part', pn, g, PART_DESC.get(pn,''))
        add_edge(gid, '包含部件', pid)
for fn, mos in FUNCS.items():
    fid = add_node(nid('func', fn), 'Function', fn, '功能', '工作头作业功能')
    for mo in mos:
        mid = add_node(nid('motion', mo), 'Motion', mo, '运动方式', '工作头运动形式')
        add_edge(fid, '通过运动', mid)
for pn, pd in PRINCIPLES.items():
    add_node(nid('princ', pn), 'Principle', pn, '技术原理', pd)
for sn, sd in SAFETY.items():
    add_node(nid('safety', sn), 'SafetyClass', sn, '防护等级', sd)
for pw, pd in POWERS.items():
    add_node(nid('power', pw), 'PowerSource', pw, '动力源', pd)
for cn, cd in CATE_USE.items():
    cid = add_node(nid('use', cn), 'UseDomain', cn, '用途领域', cd)
for mo in MOTIONS:
    add_node(nid('motion', mo), 'Motion', mo, '运动方式', '工作头运动形式')
# 部件 -> 原理 关联
PART_PRINC = {
    '单相串激电机':['电磁驱动原理'], '永磁直流电机':['电磁驱动原理'],
    '无刷电机':['电磁驱动原理','电子调速原理'], '三相异步电机':['电磁驱动原理'],
    '锂电池包':['电池管理原理'], '电池管理系统BMS':['电池管理原理'],
    '齿轮箱':['齿轮传动原理'], '行星齿轮':['齿轮传动原理'],
    '电源开关':['电子调速原理','安全控制原理'], '调速开关':['电子调速原理'],
    '正反转开关':['电子调速原理'], '电子控制器':['电子调速原理','安全控制原理'],
    '无线电干扰抑制器':['安全控制原理'], '钻头':['电磁驱动原理'],
    '夹头':['齿轮传动原理'],
}
for pn, pls in PART_PRINC.items():
    pid = nid('part', pn)
    if pid in nodes:
        for pl in pls: add_edge(pid, '依据原理', nid('princ', pl))
# 功能 -> 部件
FUNC_PARTS = {
    '钻孔':['钻头','夹头','齿轮箱'], '冲击钻孔':['钻头','齿轮箱','单相串激电机'],
    '锤击凿孔':['钻头','齿轮箱'], '切割':['锯片','齿轮箱'],
    '打磨':['砂轮','单相串激电机'], '抛光':['抛轮'],
    '紧固':['套筒','行星齿轮','扭矩控制'], '刨削':['刨刀'],
    '吸尘清洁':['电机'],
}
for fn, pls in FUNC_PARTS.items():
    fid = nid('func', fn)
    if fid in nodes:
        for pl in pls:
            pid = nid('part', pl)
            if pid in nodes: add_edge(fid, '需要部件', pid)

# ---------------------------------------------------------------- 2. 品牌 / 公司 / 集团
brand_company = {}
for p in glob.glob(os.path.join(ROOT, '电动工具竞品型号库', '型号数据', '*.json')):
    try: arr = json.load(open(p, encoding='utf-8'))
    except Exception: continue
    if not isinstance(arr, list): continue
    for r in arr:
        if not isinstance(r, dict): continue
        b = r.get('brand')
        if b and b not in brand_company:
            brand_company[b] = (r.get('company') or '', r.get('brand_group') or '')

models = loadjs('电动工具竞品型号库/查询数据/models.js', 'models')
brand_rows = models.get('brands', [])
# 品牌 logo 匹配
LOGO_DIR = os.path.join(OUT, 'assets', 'thumbs', 'logos')
logo_files = os.listdir(LOGO_DIR) if os.path.isdir(LOGO_DIR) else []
# 物理缩略图目录已删除，logo 仍内嵌在 data/images 分片中；从索引补齐文件名，保证重建不丢 logo
IMG_INDEX = os.path.join(DATA, 'images', 'index.json')
if os.path.exists(IMG_INDEX):
    logo_files = list(dict.fromkeys(logo_files + [
        os.path.basename(p) for p in json.load(open(IMG_INDEX, encoding='utf-8'))
        if 'logos/' in p
    ]))
BRAND_ALIAS = {'dongcheng':'东成','DCA':'东成','DCK':'东成','Freud':'Freud',
               'KEYSTONE':'Keystone','WOLLY 华丽':'WOLLY','切磨王 MOWAR':'切磨王',
               '新牌':'新牌','降龙':'降龙','雷威':'雷威'}
def find_logo(name, en=''):
    cands = [name] + ([en] if en else []) + [BRAND_ALIAS.get(name,''), name.split()[0] if name else '']
    for cand in cands:
        if cand and ('logo.'+cand+'.png') in logo_files: return 'assets/thumbs/logos/logo.'+cand+'.png'
    for f in logo_files:
        core=f[5:-4]
        if (name and (name in core or core in name)) or (en and en.lower()==core.lower()):
            return 'assets/thumbs/logos/'+f
    return ''
for br in brand_rows:
    b = br.get('name','')
    if not b: continue
    comp, group = brand_company.get(b, ('',''))
    bid = add_node(nid('brand', b), 'Brand', b, '品牌',
                   f"{br.get('type','')}品牌；{group}".strip('；'),
                   props=dict(en=br.get('en',''), type=br.get('type',''),
                              count=br.get('count',0), company=comp, group=group),
                   img=find_logo(b, br.get('en','')))
    if comp:
        cid = add_node(nid('company', comp), 'Company', comp, '集团/公司', group or comp)
        add_edge(cid, '拥有品牌', bid)

# ---------------------------------------------------------------- 3. 品类归一化
CAT_RULES = [
    (r'钻|drill|Drilling|冲击|impact|hammer|电锤', '钻孔类'),
    (r'锯|saw|Saw|cut|Cut|切割|剪|shear', '切割类'),
    (r'磨|grind|Grind|sand|Sand|抛|polish|砂', '打磨抛光类'),
    (r'螺丝|screw|Screw|起子|扳手|wrench|Wrench|紧固|driver|Driver|扭矩|ratchet', '紧固类'),
    (r'刨|router|Router|铣|planer|锣', '刨铣类'),
    (r'割草|绿篱|修枝|chain|blower|园林|lawn|trimmer|grass', '园林类'),
    (r'吸尘|vac|Vac|清洁|clean', '清洁类'),
    (r'电池|battery|Battery|charger|Charger', '电池与充电'),
    (r'套筒|socket|Socket|批头|bit|Bit|配件|附件|accessor|Accessor|parts|Parts', '配件附件'),
    (r'搅拌|mix|振动|vibrat', '其他作业类'),
]
def norm_cat(*vals):
    s = ' '.join(str(v or '') for v in vals)
    for pat, cat in CAT_RULES:
        if re.search(pat, s): return cat
    return '其他'
def norm_power(*vals):
    s = ' '.join(str(v or '') for v in vals)
    if re.search(r'充电|电池|锂|18V|20V|40V|cordless|battery|Battery|无绳', s): return '充电式(锂电)'
    if re.search(r'交流|220V|有线|AC|交流', s): return '交流供电'
    if re.search(r'直流|DC', s): return '直流供电'
    return ''
def norm_func(*vals):
    s = ' '.join(str(v or '') for v in vals)
    if re.search(r'锯|saw|Saw|cut|切割', s): return '切割'
    if re.search(r'磨|grind|sand|抛|砂', s): return '打磨'
    if re.search(r'钻|drill|电锤|冲击', s): return '钻孔'
    if re.search(r'螺丝|screw|起子|扳手|wrench|driver|紧固', s): return '紧固'
    if re.search(r'割草|绿篱|修枝|园林|lawn', s): return '园林养护'
    if re.search(r'吸尘|vac|清洁', s): return '吸尘清洁'
    if re.search(r'刨|router|铣', s): return '刨削'
    return ''

# ---------------------------------------------------------------- 4. 型号节点
MODEL_LIMIT = 21000  # 全量型号（约1.98万条），优先有图/有规格的型号
rows = models.get('rows', [])
# 排序：有图优先，其次有规格/参数
def mscore(r):
    return (1 if r.get('img') else 0) + (1 if r.get('s') else 0) + (1 if r.get('m') else 0)
rows_sorted = sorted(rows, key=mscore, reverse=True)[:MODEL_LIMIT]
model_by_brand = defaultdict(list)
for r in rows_sorted:
    m = r.get('m',''); b = r.get('b','')
    if not m: continue
    key = b + '|' + m
    mid = nid('model', key)
    cat = norm_cat(r.get('c'), r.get('c1'), m, r.get('n'))
    pw  = norm_power(r.get('p'), r.get('v'), r.get('bv'), m)
    fn  = norm_func(r.get('c'), r.get('c1'), m, r.get('n'))
    cid = add_node(nid('cat', cat), 'Category', cat, '品类', '电动工具/附件分类')
    mid = add_node(mid, 'Model', m, '型号',
                   r.get('n','') or m,
                   props=dict(brand=b, voltage=r.get('v',''), power=r.get('w',''),
                              torque=r.get('tq',''), rpm=r.get('rpm',''),
                              weight=r.get('kg',''), battery=r.get('bv',''),
                              capacity=r.get('ah',''), specs=r.get('s','')[:200],
                              url=r.get('u','')),
                   img='assets/thumbs/' + r.get('img','') if r.get('img') else '')
    bid = nid('brand', b)
    if bid in nodes:
        add_edge(bid, '生产型号', mid)
        model_by_brand[b].append(mid)
    add_edge(mid, '属于品类', cid)
    if pw:
        add_edge(mid, '使用动力源', nid('power', pw))
    if fn:
        fid = nid('func', fn)
        if fid in nodes: add_edge(mid, '实现功能', fid)

# ---------------------------------------------------------------- 5. 标准
stds = loadjs('电动工具测试标准与认证知识库/查询数据/standards.js', 'stds')
for r in stds.get('rows', []):
    t = r.get('t','')
    if not t: continue
    y = r.get('y','')
    sid = add_node(nid('std', t), 'Standard', t, '标准',
                   (r.get('c','')+' '+str(r.get('pg',''))).strip(),
                   props=dict(cat=r.get('c',''), year=y, status=r.get('s',''),
                              path=r.get('md','') or r.get('o','')))
    # 按标准库真实目录分类建 StdCatalog 节点，根 → 标准分类 → 标准文档
    cat = r.get('c','') or '未分类'
    scid = add_node(nid('stdcat', cat), 'StdCatalog', cat, '标准分类',
                    '标准与认证知识库目录分类')
    add_edge(nid('root','tool'), '包含标准分类', scid)
    add_edge(scid, '收录标准', sid)
# 标准号 -> 知识点依据 关联后面处理
std_by_num = {}
for id,n in nodes.items():
    if n['t']=='Standard':
        for mm in re.findall(r'(?:GB\/T|GB|IEC|EN|ISO|CISPR|UL)\s*[\d\.]+(?:-\d+)?', n['n']):
            std_by_num[mm.replace(' ','')] = id

# ---------------------------------------------------------------- 6. 测试项目（来自测试记录+测试用例）
recs = loadjs('电动工具测试记录知识库/查询数据/records.js', 'records')
test_items = Counter(r.get('item','') for r in recs.get('rows',[]) if r.get('item'))
for it, cnt in test_items.items():
    tid = add_node(nid('testitem', it), 'TestItem', it, '测试项目', f'测试记录中出现 {cnt} 次',
                   props=dict(count=cnt))
methods = loadjs('电动工具测试方法与用例库/查询数据/methods.js', 'methods')
# 方法库的测试类型也纳入测试项目（安全/EMC/性能/环境/噪声/振动/寿命）
for tt in sorted({c.get('test_type','') for c in methods['cases'] if c.get('test_type','')}):
    add_node(nid('testitem', tt), 'TestItem', tt, '测试项目', '测试方法库测试类型')
for c in methods.get('cases', []):
    nm = c.get('case_name','')
    if not nm: continue
    cid = add_node(nid('testcase', c.get('case_code','')), 'TestCase', nm, '测试用例',
                   (c.get('test_purpose','') or '')[:160],
                   props=dict(code=c.get('case_code',''), test_type=c.get('test_type',''),
                              std=c.get('applicable_std',''), equipment=c.get('test_equipment',''),
                              product=c.get('product_category','')))
    it = c.get('test_type','')
    if it:
        add_edge(cid, '属于测试项目', nid('testitem', it))
    ast = c.get('applicable_std','')
    if ast:
        for mm in re.findall(r'(?:GB\/T|GB|IEC|EN|ISO|CISPR|UL)\s*[\d\.]+(?:-\d+)?', ast):
            sid = std_by_num.get(mm.replace(' ',''))
            if sid: add_edge(cid, '依据标准', sid)

# ---------------------------------------------------------------- 7. 失效案例
fails = loadjs('电动工具测试失效案例库/查询数据/records.js', 'records')
for r in fails.get('rows', []):
    no = r.get('no','')
    if not no: continue
    fid = add_node(nid('fail', no), 'FailureCase', no, '失效案例',
                   (r.get('phenom','') or '')[:180],
                   props=dict(model=r.get('model',''), item=r.get('item',''),
                              cause=(r.get('cause','') or '')[:200],
                              avoid=(r.get('avoid','') or '')[:200],
                              dept=r.get('dept',''), sev=r.get('sev',''), date=r.get('date','')))
    if r.get('item'): add_edge(fid, '关联测试项目', nid('testitem', r.get('item')))
    # 失效部件关键词识别
    txt = (r.get('phenom','') or '') + (r.get('cause','') or '')
    for pn in ['电机','转子','定子','齿轮','轴承','开关','电池','电容','二极管','绕组','电缆','外壳']:
        if pn in txt:
            pid = nid('part', pn)
            if pid in nodes: add_edge(fid, '失效部件', pid)
            else: add_node(pid, 'Part', pn, '零部件', '从失效案例提取的部件')
            break
    md = r.get('model','')
    if md:
        # 尝试匹配已有型号（前缀匹配）
        for k,v in model_by_brand.items():
            for mid in v:
                mn = nodes[mid]['n']
                if mn and (mn in md or md[:8] in mn):
                    add_edge(fid, '涉及型号', mid); break

# ---------------------------------------------------------------- 8. 设备
eq = loadjs('电动工具测试设备与工装能力库/查询数据/equipment.js', 'equipment')
for r in eq.get('rows', []):
    code = r.get('eq_code','')
    if not code: continue
    eid = add_node(nid('eq', code), 'Equipment', r.get('eq_name','') or code, '测试设备',
                   (r.get('measure_items','') or '')[:120],
                   props=dict(code=code, model=r.get('eq_model',''), category=r.get('category',''),
                              range=r.get('range',''), accuracy=r.get('accuracy',''),
                              standard=r.get('applicable_std','')[:120]))
    # 按设备库真实分类建 EqCategory 节点，根 → 设备类别 → 设备
    ecat = r.get('category','') or '未分类'
    ecid = add_node(nid('eqcat', ecat), 'EqCategory', ecat, '设备类别',
                    '测试设备与工装能力库分类')
    add_edge(nid('root','tool'), '包含设备类别', ecid)
    add_edge(ecid, '包含设备', eid)
    mi = r.get('measure_items','')
    if mi:
        for it in test_items:
            if it and it in mi: add_edge(eid, '用于测试', nid('testitem', it))

# ---------------------------------------------------------------- 9. 知识点（3039）
for f in ['知识点库-安规.json','知识点库-EMC.json','知识点库-可靠性测试.json']:
    p = os.path.join(ROOT, '电动工具测试知识题库', f)
    if not os.path.exists(p): continue
    d = json.load(open(p, encoding='utf-8'))
    for kp in d.get('points', []):
        dm_code = kp.get('domain','')
        kid = add_node(nid('kp', kp.get('id','')), 'KnowledgePoint',
                       kp.get('title',''), domain_name(dm_code),
                       (kp.get('content','') or '')[:220],
                       props=dict(id=kp.get('id',''), basis=kp.get('basis',''),
                                  difficulty=kp.get('difficulty',''), verify=kp.get('verify',''),
                                  领域代码=dm_code))
        bs = kp.get('basis','')
        if bs:
            for mm in re.findall(r'(?:GB\/T|GB|IEC|EN|ISO|CISPR|UL)\s*[\d\.]+(?:-\d+)?', bs):
                sid = std_by_num.get(mm.replace(' ',''))
                if sid: add_edge(kid, '依据标准', sid)
        dm = add_node(nid('kpdomain', dm_code), 'KPDomain',
                      domain_name(dm_code), '知识点领域',
                      f'知识点领域代码：{dm_code}',
                      props=dict(代码=dm_code))
        add_edge(dm, '包含知识点', kid)

# ---------------------------------------------------------------- 10. 悬空边清理 + 输出
valid = set(nodes.keys())
edges = [e for e in edges if e['s'] in valid and e['t'] in valid]
# 去重
seen=set(); uniq=[]
for e in edges:
    k=(e['s'],e['r'],e['t'])
    if k not in seen: seen.add(k); uniq.append(e)
edges=uniq

# ---------------------------------------------------------------- 10.5 关系补全（根节点 + 知识点互连）
# 见 _脚本/relations.py：根节点连顶层概念、知识点按同依据标准/同领域关键词互连
import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from relations import augment_relations as _augment
_n_added = _augment(nodes, edges)
print('关系补全新增边:', _n_added)

meta = dict(name='电动工具知识图谱', build='2026-12-18',
            source='电动工具知识库六库 + 技术知识层(联网核对)',
            nodes=len(nodes), edges=len(edges),
            types=dict(Counter(n['t'] for n in nodes.values())),
            rels=dict(Counter(e['r'] for e in edges)),
            model_limit=MODEL_LIMIT)
g = dict(meta=meta, nodes=list(nodes.values()), edges=edges)
fp = os.path.join(DATA, 'graph.json')
with open(fp, 'w', encoding='utf-8') as f:
    json.dump(g, f, ensure_ascii=False, separators=(',',':'))
print('构建完成:', fp)
print('节点数:', meta['nodes'], '边数:', meta['edges'])
print('节点类型:', meta['types'])
print('关系类型:', meta['rels'])
print('文件大小: %.2f MB' % (os.path.getsize(fp)/1024/1024))
