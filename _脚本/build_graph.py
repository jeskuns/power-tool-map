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
# 集团 logo 源目录（竞品型号库/图片数据/groups），全部有图，按名称匹配
GROUP_LOGO_DIR = os.path.join(ROOT, '电动工具竞品型号库', '图片数据', 'groups')
group_logo_files = [f for f in os.listdir(GROUP_LOGO_DIR)
                    if f.lower().endswith(('.png','.jpg','.jpeg','.svg','.webp'))
                    and not f.startswith('_') and '渠道自有品牌' not in f and '备份' not in f] \
                   if os.path.isdir(GROUP_LOGO_DIR) else []
GROUP_ALIAS = {
    '博世':'Bosch','Robert Bosch':'Bosch','Robert Bosch 博世集团':'Robert Bosch',
    '牧田':'Makita','东成集团':'东成','安海':'EINHELL','泉峰':'Chervon','格力博':'Greenworks',
    '得力集团':'得力','麦太保':'Metabo','费斯托':'Festool','泛音':'FEIN','喜利得':'Hilti',
    '高壹工机':'HiKOKI','宝时得':'Positec','Positec 宝时得':'Positec','浙江中坚':'中坚',
    '浙江博大':'博大','江苏大艺':'大艺','浙江亚特':'亚特','宁波大叶':'大叶','锐奇':'锐奇',
    '锐奇股份 KEN':'锐奇','华丽电器制造有限公司':'华丽','SBD':'Stanley Black & Decker',
    'Stanley Black & Decker':'Stanley','Vontier / Fortive':'Vontier',
    'KKR / HiKOKI 高壹工机':'HiKOKI','ITW / Paslode':'ITW','ITW 伊利诺伊工具':'ITW',
    'KEYSTONE ELECTRICAL (ZHEJIANG) Co., LTD.':'KEYSTONE','Atlas Copco':'Atlas',
    '巨星科技 GreatStar':'巨星','Snap-on 实耐宝':'Snap-on','Emerson':'Emerson',
    'Husqvarna':'Husqvarna','INGCO':'INGCO','Apex Tool Group':'Apex'
}
def find_group_logo(name):
    if not name: return ''
    keys = [name]
    alias = GROUP_ALIAS.get(name,'')
    if alias: keys.append(alias)
    norm = lambda s: re.sub(r'[\s_\-—·()（）]','',s).lower()
    for k in keys:
        for f in group_logo_files:
            if norm(os.path.splitext(f)[0]) == norm(k):
                return 'assets/thumbs/groups/'+f
    for f in sorted(group_logo_files, key=lambda x:(not x.lower().endswith('.png'), x)):
        stem = norm(os.path.splitext(f)[0])
        for k in keys:
            kk = norm(k)
            if len(kk)>=2 and (kk in stem or stem in kk):
                return 'assets/thumbs/groups/'+f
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
        cid = add_node(nid('company', comp), 'Company', comp, '集团/公司', group or comp,
                       img=find_group_logo(comp))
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
# 用户口径（2026-12-22）：只保留可提取标准号的真正标准实体；管理文档、目录清单、
# 跨域介绍不进图谱。源库 n=标准号、t=文档标题，同一标准号的多份文档归并为一个节点。
stds = loadjs('电动工具测试标准与认证知识库/查询数据/standards.js', 'stds')
STD_NUM_PAT = re.compile(
    r'(?:GB/T|GB|IEC|EN|ISO|CISPR|UL|JB/T|JB|SJ/T|QB/T|VDE|CSA|ANSI|QJFF|QT|ATEX|IECEx)\s*[-]?\s*\d[\d\.\-A-Za-z/]*',
    re.I)
def norm_std_key(s):
    return re.sub(r'\s+', '', s).upper().replace('.', '-')

std_docs = defaultdict(list)
std_labels = {}
for r in stds.get('rows', []):
    nm = (r.get('n') or '').strip()
    ti = (r.get('t') or '').strip()
    mm = STD_NUM_PAT.search(nm) or (STD_NUM_PAT.search(ti) if len(ti) <= 80 else None)
    if not mm: continue
    code = re.sub(r'\s+', ' ', mm.group(0)).strip()
    k = norm_std_key(code)
    std_docs[k].append(r)
    std_labels.setdefault(k, code)

for k, rs in std_docs.items():
    code = std_labels[k]
    r = rs[0]
    titles = '；'.join(dict.fromkeys((x.get('t') or '').strip() for x in rs
                                    if (x.get('t') or '').strip()
                                    and not (x.get('t') or '').strip().isdigit()))[:160]
    add_node(nid('std', code), 'Standard', code, '标准',
             titles or (r.get('c','') + ' 标准'),
             props=dict(cat=r.get('c',''), year=r.get('y',''), status=r.get('s',''),
                        doc_name=titles, doc_count=len(rs),
                        pages=str(r.get('pg','')), format=r.get('ol',''),
                        path=r.get('md','') or r.get('o','')))
# 标准号 -> 知识点/用例依据 关联后面处理（无年份号作兜底）
std_by_num = {}
for id, n in nodes.items():
    if n['t'] == 'Standard':
        for mm in re.findall(r'(?:GB/T|GB|IEC|EN|ISO|CISPR|UL|JB/T|JB|QJFF|QT)\s*[\d\.]+(?:-\d+)?', n['n']):
            key = mm.replace(' ', '')
            std_by_num[key] = id
            std_by_num[norm_std_key(mm)] = id
            for base in (re.sub(r'-\d{4}$', '', key),
                         re.sub(r'-\d{4}$', '', norm_std_key(mm))):
                std_by_num.setdefault(base, id)
                # GB/T 与 GB 互通：让 GB/T 3883.1-2014 的引用也能命中 GB 3883.1
                std_by_num.setdefault(re.sub(r'^GBT', 'GB', base), id)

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
                              std=c.get('applicable_std',''), std_version=c.get('std_version',''),
                              equipment=c.get('test_equipment',''),
                              product=c.get('product_category',''),
                              tool_type=c.get('tool_type',''),
                              judge_rule=(c.get('judge_rule','') or '')[:300],
                              test_steps=(c.get('test_steps','') or '')[:300],
                              env_condition=(c.get('env_condition','') or '')[:160],
                              sample_require=(c.get('sample_require','') or '')[:160],
                              notes=(c.get('notes','') or '')[:160],
                              status=c.get('status',''),
                              effective_date=c.get('effective_date',''),
                              level=c.get('level',''),
                              source_id=c.get('source_id','')))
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

# ---------------------------------------------------------------- 9.5 技术知识增补（2026-12-22 联网核对）
# 依据 SAMR / openstd / IEC / ISO / UL / EVS / TI / onsemi / Infineon / TDK / NSK 等公开资料
def by_name_map():
    return {(n['t'], n['n']): i for i, n in nodes.items()}
def L(src, rel, t, name, m):
    tgt = m.get((t, name))
    if tgt: add_edge(src, rel, tgt)

SUPP_STD_CAT = '权威标准（联网核对）'
scid = add_node(nid('stdcat', SUPP_STD_CAT), 'StdCatalog', SUPP_STD_CAT, '标准分类',
                '截至 2026-12-22 联网核实的现行与即将实施标准')
add_edge(nid('root','tool'), '包含标准分类', scid)

SUPP_STDS = [
 ('GB/T 3883.1-2014','现行通用要求，2015-10-16实施、2021-12-28复审继续有效；全部代替 GB 3883.1-2008 与 GB 13960.1-2008',[]),
 ('GB/T 3883.201-2026','2026-10-30发布、2027-11-01实施（即将实施），等同 IEC 62841-2-1:2021，代替 GB/T 3883.201-2017',[('适用功能','Function','钻孔'),('适用功能','Function','冲击钻孔')]),
 ('GB/T 3883.203-2025','2025-10-31发布、2026-05-01实施（现行），手持式砂轮机、盘式抛光机与盘式砂光机专用要求',[('适用功能','Function','打磨'),('适用功能','Function','抛光')]),
 ('GB/T 3883.206-2025','2025-10-31发布、2026-05-01实施（现行），手持式锤类工具专用要求',[('适用功能','Function','冲击钻孔'),('适用功能','Function','锤击凿孔')]),
 ('GB/T 3883.401-2023','2023-09-07发布、2024-04-01实施，链锯专用要求（园林机械）',[('适用功能','Function','园林养护'),('适用功能','Function','切割')]),
 ('GB/T 3787-2026','2026-07-02发布、2027-02-01实施（即将实施），手持式电动工具的管理、使用、检查和维修安全技术要求',[]),
 ('IEC 62841-1:2014+AMD1:2025 CSV','现行合并版 Ed1.1（2025-03-06发布）；单相交直流≤250V、三相≤480V、额定输入≤3700W；电子安全关键功能第18章、锂电池系统附录K/L、开关第23章',[('对应标准','Standard','GB/T 3883.1-2014')]),
 ('EN 62841-1:2015+A11:2022+A1:2025','现行欧标合并版（2025-06-02生效）；A11 强化标志、结构、软线与噪声振动，A1 纳入 IEC 62841-1:2014/AMD1:2025',[('对应标准','Standard','IEC 62841-1:2014+AMD1:2025 CSV')]),
 ('UL 62841-1-2026','北美协调版 ANSI/UL 62841-1-2026（与 CAN/CSA-C22.2 No.62841-1-15 配套），基于 IEC 62841-1:2014+AMD1:2025 与美加国家差异',[('对应标准','Standard','IEC 62841-1:2014+AMD1:2025 CSV')]),
 ('GB 4343.1-2024','强制性国标（2026-06-01实施），代替 GB 4343.1-2018，等同采用 CISPR 14-1:2020；新增无线收发、网络端口、内置灯具与 IPT 设备测量要求',[('等同采用','Standard','CISPR 14-1:2020')]),
 ('GB/T 4343.2-2026','2026-02-27发布、2027-03-01实施（即将实施），家用电器与电动工具电磁兼容抗扰度要求，对应 CISPR 14-2',[('对应标准','Standard','CISPR 14-2:2020')]),
 ('CISPR 14-1:2020','现行第7版（2020-09-07），9 kHz–400 GHz 交/直流及电池供电设备；含无线电收发与 IPT 设备，扩展 1 GHz 以上辐射测量',[]),
 ('CISPR 14-2:2020','现行第3版（2020-08-31），家电与电动工具抗扰度产品族标准',[]),
 ('GB/T 17626 抗扰度现行版次','标准族枢纽：.2-2018 ESD、.3-2023 RS、.4-2018 EFT、.5-2019 Surge、.6-2017 CS、.8-2006 PFMF、.11-2023 DIP、.12-2023 振铃波',[]),
 ('GB 17625.1-2022','强制性国标（2024-07-01实施），每相输入电流≤16 A 设备的谐波电流发射限值',[]),
 ('GB/T 4208-2017','现行（2025-03-27复审继续有效），等同 IEC 60529:2013 含第1号修改单；IP 第一位0–6防固体、第二位0–9防水，与Ⅰ/Ⅱ/Ⅲ类防电击分属不同维度',[]),
 ('GB/T 16935.1-2023','现行（2024-04-01实施），AC≤1000V/DC≤1500V；定义基本/附加/双重/加强绝缘（3.1.30–3.1.33），含海拔与固体绝缘冲击修正',[]),
 ('GB/T 2423 环境试验现行版次','标准族枢纽：.1/.2-2008、.3-2016、.5-2019、.7-2018（含跌落，已全部代替 GB/T 2423.8-1995）、.10-2019、.17-2024、.22-2012、.34-2024、.65-2024',[]),
 ('ISO 28927-1:2019','现行第2版（2025-03-06复审确认），手持角磨机/立式磨机手柄手传振动发射实验室测量，型式试验、空载与表面磨削工况',[('适用功能','Function','打磨')]),
 ('GB 31241-2022','强制性国标（CCC 认证依据），便携式电子产品锂离子电池与电池组安全：过充/外短路/挤压/热滥用/温度循环/振动冲击跌落，2022版新增热失控蔓延要求',[]),
 ('IEC 62133-2:2017+A1:2021','现行锂体系便携二次电芯与电池组安全标准；与 GB 31241 不可互替、检测报告不互通',[]),
 ('JB/T 14887-2025','现行扳手钻夹头行业标准',[]),
 ('JB/T 14888-2025','现行手紧钻夹头行业标准',[]),
]
_m = by_name_map()
for name, desc, links in SUPP_STDS:
    sid = add_node(nid('std', name), 'Standard', name, '标准', desc,
                   props=dict(cat=SUPP_STD_CAT, status='联网核对 2026-12-22'))
    add_edge(scid, '收录标准', sid)
    for rel, t, tgt in links: L(sid, rel, t, tgt, _m)

SUPP_PRINS = [
 ('电子换向原理（六步换相/FOC）','三相逆变器按霍尔信号每 60° 电角换相（每相导通 120°、悬空 60°），或采用 FOC 矢量控制，由 MOSFET 全桥实现',[('细化','Principle','电子调速原理')]),
 ('无感反电动势检测原理','检测悬空相反电动势过零点，再延迟约 30° 电角换相以保持定子磁场超前转子约 90°；静止时无反电动势需特殊启动处理',[('细化','Principle','电子换向原理（六步换相/FOC）')]),
 ('双重绝缘与加强绝缘防护原理','基本绝缘+附加绝缘，或提供同等防护的加强绝缘，无接地；IEC 62841-1 耐压按绝缘类型在附录D给值',[('细化','Principle','安全控制原理')]),
 ('SELV 安全特低电压原理','Ⅲ类工具由安全隔离变压器取得 SELV 供电；具体电压上限须按适用产品标准判定',[('细化','Principle','安全控制原理')]),
 ('绝缘配合原理（间隙/爬电/CTI）','电气间隙防瞬时空气击穿（受冲击电压与海拔影响，>2000m 需修正）；爬电距离防沿面起痕（受工作电压、污染等级与 CTI 材料组别影响），爬电不得小于间隙',[]),
 ('锂电池热失控与 BMS 保护原理','单体内短路或隔膜破损可触发热失控并向相邻电芯扩散；BMS 采样精度与保护响应速度是关键屏障，GB 31241-2022 新增热蔓延要求',[('细化','Principle','电池管理原理')]),
]
_m = by_name_map()
for name, desc, links in SUPP_PRINS:
    pid = add_node(nid('princ', name), 'Principle', name, '技术原理', desc)
    for rel, t, tgt in links: L(pid, rel, t, tgt, _m)

# 类型、名称、所属系统、描述、补充关系
SUPP_PARTS = [
 ('Part','无刷电机定子绕组','动力系统','三相电枢绕组置于定子、永磁体在转子（与有刷电机相反）；定子绕组产生梯形反电动势',[('依据原理','Principle','电子换向原理（六步换相/FOC）')]),
 ('Part','无刷电机永磁转子','动力系统','转子永磁体提供恒定磁场，位置由霍尔传感器或反电动势估算决定换相时序',[('依据原理','Principle','电子换向原理（六步换相/FOC）')]),
 ('Part','霍尔位置传感器','控制系统','常用3只霍尔锁存器按120°电角布置，转子每转60°电角信号组合变化一次；低速/零速大扭矩须有传感器换向',[('依据原理','Principle','电子换向原理（六步换相/FOC）')]),
 ('Part','碳刷','动力系统','有刷电机中与换向器滑动接触传导电流，属消耗件；弹簧压力过小产生火花或拉弧，过大加速磨损',[]),
 ('Part','换向铜片换向器','动力系统','铜片与云母绝缘构成，配合碳刷完成机械换相；沟槽、云母突出、片间短路是异常火花主因',[]),
 ('Part','深沟球轴承','传动系统','滚珠轴承，高速低摩擦；2RS/ZZ 密封型通常按计算寿命免维护',[]),
 ('Part','滚针轴承（部件）','传动系统','径向截面小、承载高，适合紧凑齿轮箱；润滑与密封要求高',[]),
 ('Part','18650 圆柱电芯','动力系统','直径18 mm×高65 mm（"0"表示圆柱形），电动工具电池包常见串并联单元',[('依据原理','Principle','锂电池热失控与 BMS 保护原理')]),
 ('Part','21700 圆柱电芯','动力系统','直径21 mm×高70 mm，单体容量与能量较18650提升，工具与电动车共用平台',[('依据原理','Principle','锂电池热失控与 BMS 保护原理')]),
 ('Part','4680 大圆柱电芯','动力系统','直径46 mm×高80 mm，全极耳降低内阻、支持快充；主要应用于电动车领域，工具包仅作跨域参考',[]),
 ('Part','功率 MOSFET','控制系统','100V 级低压 MOSFET 用于电池工具三相 B6 逆变器及 BMS 断开开关；低 Rds(on) 与低 Qg 降低导通与开关损耗',[('依据原理','Principle','电子换向原理（六步换相/FOC）')]),
 ('Part','IGBT','控制系统','中高压（>600V）中低频功率器件，有关断拖尾电流；适合大功率可移式或工业驱动，低压电池工具以 MOSFET 为主',[]),
 ('Part','NTC 热敏电阻','控制系统','负温度系数温度传感器，用于电池包与电机绕组测温并接入充电控制及 BMS',[('依据原理','Principle','锂电池热失控与 BMS 保护原理')]),
 ('Part','自锁夹头','工作头与附件','无扳手三爪夹紧机构靠旋转外套驱动螺母压紧爪片；JB/T 14888-2025（手紧）、JB/T 14887-2025（扳手）现行',[('依据标准','Standard','JB/T 14888-2025')]),
 ('Part','减震手柄','外壳与结构','弹性体/阻尼材料与副手柄降低手传振动；EN 62841-1 A11:2022 附录I 要求从源头降低噪声振动',[('依据原理','Principle','振动抑制原理')]),
 ('Part','防尘密封圈','外壳与结构','O形圈/唇形密封阻挡粉尘水汽进入齿轮箱与轴承；IP54 等标称需按 GB/T 4208-2017 验证',[('依据标准','Standard','GB/T 4208-2017')]),
 ('Material','漆包线（电磁线）','动力系统','绕组用绝缘铜线，耐热等级按 GB 11021/IEC 60085；如200级聚酰胺酰亚胺复合聚酯亚胺漆包铜圆线（GB/T 6109.19/20）',[]),
 ('Material','行星齿轮润滑脂','传动系统','锂基/复合锂基或合成脂；填充量按转速取自由空间 1/3–2/3，温度>70°C 每升15°C补脂周期减半，不同稠化剂不可混用',[('用于部件','Part','行星齿轮')]),
 ('Material','加强绝缘结构','外壳与结构','单一绝缘系统提供等同双重绝缘的电击防护，可由多层构成但各层不能单独试验（GB/T 16935.1-2023 3.1.33）；Ⅱ类工具核心',[('依据标准','Standard','GB/T 16935.1-2023'),('依据原理','Principle','双重绝缘与加强绝缘防护原理')]),
 ('Material','弹性体阻尼材料','外壳与结构','用于减震手柄与减振衬套，通过滞后耗能降低手传振动',[('依据原理','Principle','振动抑制原理')]),
]
_m = by_name_map()
for typ, name, group, desc, links in SUPP_PARTS:
    pid = add_node(nid(typ.lower(), name), typ, name, group, desc)
    gid = nid('pgroup', group)
    if gid in nodes: add_edge(gid, '包含部件' if typ=='Part' else '包含材料', pid)
    for rel, t, tgt in links: L(pid, rel, t, tgt, _m)

SUPP_TESTS = [
 ('电子安全功能（SCF）试验','IEC 62841-1 第18章（AMD1 强化）：模拟电子电路单一故障，工具不得误启动、失控或起火',[('依据标准','Standard','IEC 62841-1:2014+AMD1:2025 CSV')]),
 ('谐波电流发射试验','按 GB 17625.1-2022，每相输入电流≤16 A 设备的谐波电流发射限值',[('依据标准','Standard','GB 17625.1-2022')]),
 ('射频电磁场辐射抗扰度 RS','GB/T 17626.3-2023',[('依据标准','Standard','GB/T 17626 抗扰度现行版次')]),
 ('电快速瞬变脉冲群 EFT','GB/T 17626.4-2018（2019-01-01实施）',[('依据标准','Standard','GB/T 17626 抗扰度现行版次')]),
 ('浪涌（冲击）抗扰度','GB/T 17626.5-2019（2020-01-01实施）',[('依据标准','Standard','GB/T 17626 抗扰度现行版次')]),
 ('射频场感应传导骚扰抗扰度 CS','GB/T 17626.6-2017；修订计划 20250894-T-469 正在批准',[('依据标准','Standard','GB/T 17626 抗扰度现行版次')]),
 ('恒定湿热试验（Cab）','GB/T 2423.3-2016；电动工具常在潮态处理后复测绝缘电阻与电气强度',[('依据标准','Standard','GB/T 2423 环境试验现行版次')]),
 ('正弦振动试验（Fc）','GB/T 2423.10-2019，定频与扫频，可用于寻找共振点',[('依据标准','Standard','GB/T 2423 环境试验现行版次')]),
 ('粗率操作冲击试验（Ec，含跌落）','GB/T 2423.7-2018，已全部代替 GB/T 2423.8-1995；与 GB/T 3883.1 工具专用跌落条款并行',[('依据标准','Standard','GB/T 2423 环境试验现行版次')]),
 ('电池包安全滥用试验','GB 31241-2022 / IEC 62133-2:2017+A1:2021：过充、外短路、挤压、热滥用、温度循环、振动冲击跌落，判定不起火不爆炸',[('依据标准','Standard','GB 31241-2022')]),
 ('电池循环寿命试验','行业通用检测实践：25±5°C、1C 充放、每50/100次容量标定，衰减至初始80%为终止判据；非 GB 31241 强制条款',[('测试对象','Part','锂电池包')]),
 ('手柄振动发射测量','ISO 28927-1:2019（型式试验、空载、规定砂轮、表面磨削）；IEC 62841-2-x 附录I 亦有对应测量',[('依据标准','Standard','ISO 28927-1:2019')]),
]
_m = by_name_map()
for name, desc, links in SUPP_TESTS:
    tid = add_node(nid('testitem', name), 'TestItem', name, '测试项目', desc)
    for rel, t, tgt in links: L(tid, rel, t, tgt, _m)

SUPP_FAILS = [
 ('碳刷磨损过度/弹簧压力衰减导致换向火花','碳刷到限、弹簧回弹减弱或刷握积碳使接触电阻上升、换向火花增大；诊断看火花颜色、剩余长度与弹簧状态',[('涉及部件','Part','碳刷')]),
 ('换向器沟槽/云母突出/片间短路','换向器表面拉毛、云母未下刻或片间绝缘下降导致局部集中火花与烧蚀，严重需换电枢',[('涉及部件','Part','换向铜片换向器')]),
 ('霍尔传感器失效/换相错序','霍尔信号组合不按 60° 电角顺序变化会造成转矩下降、振动、失步甚至堵转',[('涉及部件','Part','霍尔位置传感器'),('相关原理','Principle','电子换向原理（六步换相/FOC）')]),
 ('功率 MOSFET 过热击穿/导通电阻上升','Rds(on) 与 Qg 决定导通与开关损耗，散热不足导致 SOA 越界；BMS 断开开关同样可能失效',[('涉及部件','Part','功率 MOSFET')]),
 ('锂电芯热失控蔓延/BMS 保护失效','单体内短路触发热失控并向相邻电芯扩散；采样精度不足或保护响应延迟使最后屏障失效，GB 31241-2022 新增蔓延考核',[('涉及部件','Part','锂电池包'),('相关原理','Principle','锂电池热失控与 BMS 保护原理')]),
 ('行星齿轮润滑脂劣化/轴承早期失效','润滑不良是轴承早期失效的主要类别；>70°C 每升15°C补脂周期减半，过量填充亦致温升',[('涉及部件','Part','滚针轴承（部件）'),('涉及部件','Material','行星齿轮润滑脂')]),
 ('绝缘老化/爬电起痕导致介电强度失败','湿热与污染降低表面耐电痕化能力，爬电路径形成碳化通道；CTI 组别与污染等级决定风险',[('相关原理','Principle','绝缘配合原理（间隙/爬电/CTI）')]),
 ('防尘密封圈破损导致粉尘侵入','密封失效使粉尘进入齿轮箱与轴承，加剧磨粒磨损；IP 标称需按 GB/T 4208-2017 验证',[('涉及部件','Part','防尘密封圈')]),
 ('ESD 导致控制器复位/误启动','静电放电可造成性能下降或逻辑复位；EN 62841-1 A11:2022 对防误启动有约束',[('涉及部件','Part','电子控制器'),('依据标准','Standard','GB/T 17626 抗扰度现行版次')]),
 ('夹头自锁机构失效导致工作头脱落','三爪夹紧力不足或机构磨损造成钻具松脱；相关专用要求在 IEC 62841-2-1 / JB/T 14887-14888-2025',[('涉及部件','Part','自锁夹头')]),
]
_m = by_name_map()
for name, desc, links in SUPP_FAILS:
    fid = add_node(nid('failmode', name), 'FailureMode', name, '典型失效模式', desc)
    for rel, t, tgt in links: L(fid, rel, t, tgt, _m)

# ---------------------------------------------------------------- 9.6 顶层类目重构（用户拍板 2026-12-22）
# 顶层按实体类型切（产品/结构/功能/材料/集团品牌/标准/安全/工艺/供应链/使用维护/市场），
# 不按工具品种切；「电动工具/园林工具/锂电工具」是产品实体，与材料/标准/品牌平级。
ROOT_ID = nid('root','tool')
# 1) 根节点只连 11 大类，清掉旧的全部出边与标准库目录节点
edges[:] = [e for e in edges if e['s'] != ROOT_ID]
catalog_ids = {i for i,n in nodes.items() if n['t']=='StdCatalog'}
for i in catalog_ids: nodes.pop(i, None)
edges[:] = [e for e in edges
            if e['s'] not in catalog_ids and e['t'] not in catalog_ids]

TOP_CATS = [
 ('产品','整机、部件、配件耗材与产品品种'),
 ('结构','结构形式、传动方式、防护结构、绝缘结构与人机外观'),
 ('功能','作业功能、功能参数与控制功能'),
 ('材料','金属、工程塑料、绝缘、磁性、电池材料与表面处理'),
 ('集团品牌','品牌、集团母公司、子品牌、授权关系与商标'),
 ('标准','国家标准、行业标准、国际标准、企业标准与认证'),
 ('安全','危险类型、防护要求、试验项目与事故案例'),
 ('工艺','制造、装配、检测与表面处理工艺'),
 ('供应链','产业基地、供应商、代工厂、仓储与销售渠道（店铺资质属渠道属性）'),
 ('使用与维护','应用场景、作业环境、操作步骤、维护保养、故障现象与维修方案'),
 ('市场','价格区间、销量、用户评价、竞品与需求层级'),
]
top_ids = {}
for name, desc in TOP_CATS:
    tid = add_node(nid('top', name), 'TopCategory', name, '顶层类目', desc)
    top_ids[name] = tid
    add_edge(ROOT_ID, '涵盖大类', tid)

# 2) 现有实体按类型挂到对应大类（不改原有边，只增加归属边）
TYPE_TO_TOP = {
 'PartGroup':'结构','Part':'产品','Function':'功能','Motion':'结构','Principle':'功能',
 'SafetyClass':'结构','PowerSource':'结构','UseDomain':'使用与维护','KPDomain':'安全',
 'Brand':'集团品牌','Company':'集团品牌','Category':'产品','Standard':'标准',
 'TestItem':'安全','TestCase':'安全','FailureCase':'安全','Equipment':'工艺',
 'EqCategory':'工艺','KnowledgePoint':'安全','Material':'材料','FailureMode':'安全'
}
_by_type = defaultdict(list)
for i,n in nodes.items(): _by_type[n['t']].append(i)
for t, top in TYPE_TO_TOP.items():
    for i in _by_type[t]: add_edge(i, '归属大类', top_ids[top])

# 3) 子类目：归属大类 → 细分 → 子类目 → 归类 → 实体
# 店铺资质放供应链/销售渠道，不进品牌层
SUBCATS = [
 ('产品','整机',[]),('产品','部件',[]),('产品','配件耗材',[]),
 ('产品','钻孔工具',[('Function','钻孔')]),('产品','切割工具',[('Function','切割')]),
 ('产品','磨削工具',[('Function','打磨')]),('产品','紧固工具',[('Function','紧固')]),
 ('产品','园林工具',[('Function','园林养护')]),('产品','测量工具',[]),
 ('结构','结构形式',[]),('结构','传动方式',[]),('结构','防护结构',[]),
 ('结构','绝缘结构',[('SafetyClass','Ⅰ类工具'),('SafetyClass','Ⅱ类工具'),('SafetyClass','Ⅲ类工具')]),
 ('结构','人机与外观',[]),
 ('功能','作业功能',[('Function','钻孔'),('Function','切割'),('Function','打磨'),('Function','紧固')]),
 ('功能','功能参数',[]),('功能','控制功能',[]),
 ('材料','金属材料',[]),('材料','工程塑料',[]),('材料','绝缘材料',[]),
 ('材料','磁性材料',[]),('材料','电池材料',[]),('材料','表面处理',[]),
 ('集团品牌','品牌',[('Brand',None)]),('集团品牌','集团母公司',[('Company',None)]),
 ('集团品牌','子品牌',[]),('集团品牌','授权关系',[]),('集团品牌','商标',[]),
 ('标准','国家标准',[]),('标准','行业标准',[]),('标准','国际标准',[]),
 ('标准','企业标准',[]),('标准','认证',[]),
 ('安全','危险类型',[]),('安全','防护要求',[]),('安全','试验项目',[]),('安全','受试机型',[]),
 ('安全','测试方案',[]),('安全','标准条款',[]),('安全','测试流程',[]),
 ('安全','事故案例',[('FailureCase',None)]),
 ('工艺','制造工艺',[]),('工艺','装配工艺',[]),('工艺','检测工艺',[('Equipment',None)]),('工艺','表面处理工艺',[]),
 ('供应链','产业基地',[]),('供应链','原材料供应商',[]),('供应链','零部件供应商',[]),('供应链','代工厂',[]),
 ('供应链','仓储',[]),('供应链','销售渠道',[]),('供应链','店铺资质',[]),
 ('使用与维护','应用场景',[('UseDomain',None)]),('使用与维护','作业环境',[]),
 ('使用与维护','操作步骤',[]),('使用与维护','维护保养',[]),
 ('使用与维护','故障现象',[('FailureMode',None)]),('使用与维护','维修方案',[]),
 ('使用与维护','使用寿命',[]),
 ('市场','价格区间',[]),('市场','销量',[]),('市场','用户评价',[]),('市场','竞品',[]),('市场','需求层级',[]),
]
sub_ids = {}
for top, name, links in SUBCATS:
    sid = add_node(nid('subcat', top+'/'+name), 'SubCategory', name, '子类目',
                   f'{top} → {name}')
    sub_ids[(top,name)] = sid
    add_edge(top_ids[top], '细分', sid)
    for t, nm in links:
        for i in _by_type.get(t, []):
            if nm is None or nodes[i]['n'] == nm:
                add_edge(sid, '归类', i)

# 4) 叶片熵增：材料/参数/认证等实体（用户列出的具体项）
LEAF_MATERIALS = [
 ('工程塑料',['PA6','PA66','PBT','ABS']),('绝缘材料',['云母','环氧树脂']),
 ('磁性材料',['钕铁硼磁钢']),('电池材料',['三元正极材料','磷酸铁锂']),
 ('金属材料',['硅钢片','铝合金']),('表面处理',['镀锌','发黑'])
]
for parent, names in LEAF_MATERIALS:
    for nm in names:
        mid = add_node(nid('material', nm), 'Material', nm, parent, f'{parent}：{nm}')
        add_edge(sub_ids[('材料',parent)], '归类', mid)
        add_edge(mid, '归属大类', top_ids['材料'])
# 功能参数与控制功能实体
for nm in ['转速','扭矩','功率','夹持规格']:
    pid = add_node(nid('param', nm), 'Property', nm, '功能参数', f'功能参数：{nm}')
    add_edge(sub_ids[('功能','功能参数')], '归类', pid)
for nm in ['调速','软启动','无刷控制','恒扭']:
    cid = add_node(nid('control', nm), 'ControlFeature', nm, '控制功能', f'控制功能：{nm}')
    add_edge(sub_ids[('功能','控制功能')], '归类', cid)
# 安全试验项目
for nm in ['空载试验','绝缘电阻测量','耐压']:
    tid = add_node(nid('testitem', nm), 'TestItem', nm, '试验项目', f'安全试验项目：{nm}')
    add_edge(sub_ids[('安全','试验项目')], '归类', tid)
# 认证实体
for nm in ['CE 认证','3C 认证']:
    cid = add_node(nid('std', nm), 'Standard', nm, '认证', f'认证：{nm}')
    add_edge(sub_ids[('标准','认证')], '归类', cid)
# 产品品种实体（品种是产品实体，不是类目）
for nm, fn in [('电动工具','钻孔'),('园林工具','园林养护'),('锂电工具','紧固')]:
    vid = add_node(nid('variety', nm), 'ProductVariety', nm, '产品品种', f'产品品种：{nm}')
    add_edge(sub_ids[('产品','整机')], '归类', vid)
    fid = nid('func', fn)
    if fid in nodes: add_edge(vid, '典型功能', fid)

# 5) 材料—产品「使用」、标准—产品「适用」：类目级关系（逐型号/逐材料实例需字段数据补充）
_use = defaultdict(list)
for parent, names in LEAF_MATERIALS:
    for nm in names: _use[parent].append(nid('material', nm))
for parent, targets in [
 ('工程塑料',[('产品','部件')]),('绝缘材料',[('结构','绝缘结构')]),
 ('磁性材料',[('产品','部件')]),('电池材料',[('产品','部件')]),
 ('金属材料',[('结构','结构形式')]),('表面处理',[('结构','人机与外观')])
]:
    for mid in _use.get(parent, []):
        for tp, sn in targets: add_edge(mid, '使用', sub_ids[(tp,sn)])
for std_name, targets in [
 ('GB/T 3883.1-2014',[('产品','整机')]),
 ('GB/T 3883.201-2026',[('产品','钻孔工具')]),
 ('GB/T 3883.203-2025',[('产品','磨削工具')]),
 ('GB 4343.1-2024',[('产品','整机')]),
 ('GB 31241-2022',[('产品','部件')])
]:
    sid = nid('std', std_name)
    if sid in nodes:
        for tp, sn in targets: add_edge(sid, '适用', sub_ids[(tp,sn)])

# ---------------------------------------------------------------- 9.7 合规审查实例级补强（2026-12-22）
# 只用真实数据：测试记录库 3601 条 / 955 受试机型、失效案例 93 条、方法库大纲 324 条
# 打通「受试机型 → 经历测试 / 测试不合格 / 遵循企标 / 涉及失效案例」及标准号细分
tstat = defaultdict(lambda: dict(cnt=0, bad=0, items=set(), depts=set(), dates=[]))
for r in recs['rows']:
    m = (r.get('model') or '').strip()
    if not m: continue
    st = tstat[m]
    st['cnt'] += 1
    if r.get('res') in ('不合格', '余量小'): st['bad'] += 1
    if r.get('item'): st['items'].add(r['item'])
    if r.get('dept'): st['depts'].add(r['dept'])
    if r.get('date'): st['dates'].append(r['date'])

testmodel_ids = {}
for m, st in tstat.items():
    tid = add_node(nid('testmodel', m), 'TestModel', m, '受试机型',
                   f'测试记录 {st["cnt"]} 次，不合格/余量小 {st["bad"]} 次',
                   props=dict(测试次数=st['cnt'], 不合格次数=st['bad'],
                              测试项目='、'.join(sorted(st['items'])),
                              部门='、'.join(sorted(st['depts'])),
                              最近日期=max(st['dates']) if st['dates'] else '',
                              来源='测试记录库'))
    testmodel_ids[m] = tid
    add_edge(tid, '归属大类', top_ids['安全'])
    add_edge(sub_ids[('安全','受试机型')], '归类', tid)

for r in recs['rows']:
    m = (r.get('model') or '').strip()
    it = r.get('item','')
    if not m or not it: continue
    tm, ti = testmodel_ids.get(m), nid('testitem', it)
    if tm and ti in nodes:
        add_edge(tm, '经历测试', ti)
        if r.get('res') in ('不合格', '余量小'):
            add_edge(tm, '测试不合格', ti)

for r in fails['rows']:
    m = (r.get('model') or '').strip()
    no = r.get('no','')
    if m in testmodel_ids and no:
        add_edge(nid('fail', no), '涉及机型', testmodel_ids[m])

# 测试大纲/企标（QJFF/QT 系列）建为 Standard 节点，归属「标准 → 企业标准」
outline_by_code = defaultdict(lambda: dict(name='', cat='', n=0))
for o in methods.get('outlines', []):
    code = o.get('documentCode','')
    if not code: continue
    d = outline_by_code[code]
    d['name'] = o.get('documentName','') or d['name']
    d['cat'] = o.get('documentCategory','') or d['cat']
    d['n'] += 1
for code, d in outline_by_code.items():
    is_ent = code.startswith('QJFF') or d['cat'] == '企标'
    cat = '企业标准' if is_ent else '测试大纲'
    sid = add_node(nid('std', code), 'Standard', code, cat, d['name'],
                   props=dict(cat=cat, doc_name=d['name'], status='现行',
                              outline_count=d['n'], source='测试方法与用例库大纲'))
    add_edge(sid, '归属大类', top_ids['标准'])
    add_edge(sub_ids[('标准','企业标准')], '归类', sid)
for o in methods.get('outlines', []):
    code, am = o.get('documentCode',''), o.get('applicableModels','')
    if not code or not am: continue
    sid = nid('std', code)
    for tok in {t.strip() for t in re.split(r'[、,，/()（）\s]+', am) if t.strip()}:
        if tok in testmodel_ids:
            add_edge(testmodel_ids[tok], '遵循企标', sid)

# 按标准号前缀把标准细分到「国家标准 / 行业标准 / 国际标准」
std_prefix = {
    'GB': r'^(?:GB/T|GB)\s*\d', 'JB': r'^(?:JB/T|JB)\s*\d',
    'IEC': r'^IEC\s*\d', 'ISO': r'^ISO\s*\d',
    'CISPR': r'^CISPR\s*\d', 'EN': r'^EN\s*\d', 'UL': r'^UL\s*\d',
}
std_sub = {'GB': ('标准','国家标准'), 'JB': ('标准','行业标准'),
           'IEC': ('标准','国际标准'), 'ISO': ('标准','国际标准'),
           'CISPR': ('标准','国际标准'), 'EN': ('标准','国际标准'),
           'UL': ('标准','国际标准')}
for i, n in list(nodes.items()):
    if n['t'] != 'Standard': continue
    for k, pat in std_prefix.items():
        if re.search(pat, n['n'], re.I) or re.search(pat, n['p'].get('doc_name',''), re.I):
            add_edge(sub_ids[std_sub[k]], '归类', i)
            break

# ---------------------------------------------------------------- 9.8 标准系列与试验层级（支撑逐级下钻）
# 链路：标准 → 国家标准 → GB 3883 系列 → GB 3883.1 → 温升 → 知识点/用例/失效案例
SERIES_RULES = [
 ('GB 3883 系列',  r'^(?:GB/T|GB)\s*3883(?:[\.\-\s]|$)', ('标准','国家标准')),
 ('GB 4343 系列',  r'^(?:GB/T|GB)\s*4343(?:[\.\-\s]|$)', ('标准','国家标准')),
 ('GB 4706 系列',  r'^(?:GB/T|GB)\s*4706(?:[\.\-\s]|$)', ('标准','国家标准')),
 ('IEC 62841 系列',r'^(?:IEC|EN)\s*62841(?:[\.\-\s]|$)', ('标准','国际标准')),
 ('IEC 60745 系列',r'^(?:IEC|EN)\s*60745(?:[\.\-\s]|$)', ('标准','国际标准')),
 ('IEC 61000 系列',r'^(?:IEC|EN)\s*61000(?:[\.\-\s]|$)', ('标准','国际标准')),
 ('CISPR 系列',    r'^CISPR\s*\d',                       ('标准','国际标准')),
 ('UL 工具系列',   r'^UL\s*(?:60745|62841|82)(?:[\.\-\s]|$)', ('标准','国际标准')),
]
std_ids_all = [i for i, n in nodes.items() if n['t'] == 'Standard']
for sname, pat, parent in SERIES_RULES:
    matched = [i for i in std_ids_all if re.search(pat, nodes[i]['n'], re.I)]
    if len(matched) < 2: continue
    sid = add_node(nid('subcat', parent[0]+'/'+parent[1]+'/'+sname), 'SubCategory',
                   sname, '标准系列', f'{sname}：{len(matched)} 项标准')
    add_edge(sub_ids[parent], '细分', sid)
    for i in matched:
        add_edge(sid, '归类', i)

# 依据知识点的 basis（标准号）与标题/内容（试验项目关键词）建立 标准 → 涵盖试验 → 试验项目
testitem_by_name = {n['n']: i for i, n in nodes.items() if n['t'] == 'TestItem'}
TEST_KW = {
 '温升': ['温升','发热试验','绕组温度'],
 '泄漏电流': ['泄漏电流'],
 '耐压': ['耐压','介电强度','电气强度'],
 '接地': ['接地电阻','保护接地','接地端子'],
 '绝缘电阻': ['绝缘电阻'],
 '电缆弯曲': ['电缆弯曲','软线固定','电源线弯曲'],
 '空载试验': ['空载试验','空载转速','空载电流'],
 '特性曲线': ['特性曲线','堵转','负载特性'],
 'EMC': ['传导骚扰','辐射骚扰','静电放电','骚扰功率','EMC'],
}
basis_pat = re.compile(r'(?:GB/T|GB|IEC|EN|ISO|CISPR|UL|JB/T|JB)\s*[\d\.]+(?:-\d+)?')
for i, n in nodes.items():
    if n['t'] != 'KnowledgePoint': continue
    txt = (n['n'] or '') + ' ' + (n['d'] or '')
    sids = set()
    for mm in basis_pat.findall(n['p'].get('basis', '')):
        key = mm.replace(' ', '').replace('/', '')
        base = re.sub(r'-\d{4}$', '', key)
        for k in (key, norm_std_key(mm), base,
                  re.sub(r'^GBT', 'GB', base),
                  re.sub(r'-\d{4}$', '', norm_std_key(mm))):
            if k in std_by_num: sids.add(std_by_num[k])
    if not sids: continue
    for item, kws in TEST_KW.items():
        if item in testitem_by_name and any(k in txt for k in kws):
            for sid in sids:
                add_edge(sid, '涵盖试验', testitem_by_name[item])

# 试验项目 → 涵盖知识点（标题/内容含试验关键词，标题命中优先，每项目最多 30 条）
kp_by_item = defaultdict(list)
for i, n in nodes.items():
    if n['t'] != 'KnowledgePoint': continue
    for item, kws in TEST_KW.items():
        if item in testitem_by_name:
            if any(k in (n['n'] or '') for k in kws): kp_by_item[item].append((0, i))
            elif any(k in (n['d'] or '') for k in kws): kp_by_item[item].append((1, i))
for item, pairs in kp_by_item.items():
    pairs.sort(key=lambda x: x[0])
    for _, kid in pairs[:30]:
        add_edge(testitem_by_name[item], '涵盖知识点', kid)
# 试验项目 → 涵盖用例（用例名称命中）
for i, n in nodes.items():
    if n['t'] != 'TestCase': continue
    for item in TEST_KW:
        if item in testitem_by_name and item in (n['n'] or ''):
            add_edge(testitem_by_name[item], '涵盖用例', i)

# ---------------------------------------------------------------- 9.9 供应链 / 产业基地（2026-12-22 联网核对）
# 用户口径：电动工具供应链高度透明——永康 / 启东两大基地，整机厂共用供应商。
# 只写公开披露可核实事实（上市公司招股书/年报、企业官网、权威媒体），逐条标注来源；
# 不臆造 B2B 名录级供应关系，无法核实的共用关系不进图谱。
# 来源 A 华之杰(603400)招股书/年报/中国日报2025-06上市报道：客户 百得、TTI、博世、牧田、
#       大叶股份、东成集团、佳世达；产品 智能开关/智能控制器/无刷电机/精密结构件。
# 来源 B 夏厦精密招股书/中国日报2023-05过会：客户 牧田、博世、泉峰（电动工具齿轮/小模数齿轮）。
# 来源 C 央广网2024-08：启东吕四港"中国电动工具第一城"，整机及零配件企业 800+，25 类 200+ 品种；
#       东成 2023 营收 61.88 亿、整机销量 2710 万台、连续 11 年全国销量第一。
# 来源 D 中新网2014-05 引中坚科技招股书：永康吴氏家族金磐/博大/中坚；中坚 2011 年关联采购
#       锐能工贸/博亿铝压铸/盛泰动力/辉腾工具配件厂（历史披露，含已注销/被并购主体）。
# 来源 E 中国日报2026-08 引德硕科技招股书：电锤电镐 ODM，全球份额 10%（全球第二/国内第一）；
#       客户 ADEO、Kingfisher、LIDL、TTI、宝时得、公牛工具、得力科技。

def _find_node(t, name):
    """按类型+名称找已有节点 id；优先精确，其次名称包含。"""
    if not name: return ''
    for i, n in nodes.items():
        if n['t'] == t and n['n'] == name: return i
    for i, n in nodes.items():
        if n['t'] == t and name in (n['n'] or ''): return i
    return ''

# 9.9.1 产业基地（新类型 IndustrialBase）
BASES = [
    ('永康基地', '浙江永康',
     '广度型基地：通用 DIY / 无绳工具 / 角磨 / 多件套装 / 园林工具；五金产业集群，'
     '金磐、博大、中坚（吴氏家族）与锐奇股份聚集，中坚科技、锐奇股份先后上市。',
     '来源D 中新网2014-05引中坚科技招股书'),
    ('启东基地', '江苏南通启东吕四港',
     '深度型基地："中国电动工具第一城"，整机及零配件加工企业 800 多家，可产电锤/电钻/电刨/'
     '电锯/磨光机等 25 类 200 多个品种；重载工业电锤、专业冲击、大功率有线建筑工具见长，'
     '东成为龙头（2023 营收 61.88 亿、整机销量 2710 万台、连续 11 年全国销量第一）。',
     '来源C 央广网2024-08'),
]
base_ids = {}
for nm, loc, desc, src in BASES:
    bid = add_node(nid('base', nm), 'IndustrialBase', nm, '产业基地', desc,
                   props=dict(location=loc, source=src))
    base_ids[nm] = bid
    add_edge(bid, '归属大类', top_ids['供应链'])
    add_edge(sub_ids[('供应链','产业基地')], '归类', bid)

# 9.9.2 供应商（新类型 Supplier），客户尽量挂到已有 Company 节点
# (名称, 股票代码, 供应部件, 可核实客户公司节点名, 描述, 来源, 子类目)
SUPPLIERS = [
    ('苏州华之杰电讯股份有限公司', '603400',
     '智能开关、智能控制器、无刷电机、精密结构件',
     ['东成集团','宁波大叶','Stanley Black & Decker 史丹利百得','TTI 创科实业 Techtronic Industries',
      'Robert Bosch 博世集团','牧田'],
     '2025-06-20 上交所主板上市；2024 年电动工具零部件收入 12.89 亿元，海外营收占比超 60%；'
     '越南/墨西哥/美国设厂。同时供货启东基地的东成与浙江的大叶，是跨基地桥接供应商。',
     '来源A 招股书/年报/中国日报2025-06', '零部件供应商'),
    ('浙江夏厦精密制造股份有限公司', '001306',
     '小模数齿轮、电动工具齿轮、减速机配件',
     ['牧田','Robert Bosch 博世集团','泉峰'],
     '2023-05 创业板 IPO 过会，小模数齿轮行业优势企业；与牧田、博世、泉峰等长期合作。'
     '与华之杰共同供货牧田、博世，形成第二重叠点。',
     '来源B 招股书/中国日报2023-05', '零部件供应商'),
    ('永康市锐能工贸', '', '电动工具配件', ['浙江中坚'],
     '中坚科技招股书披露的永康本地关联采购方（2011 年）。',
     '来源D 中新网2014-05引中坚科技招股书', '零部件供应商'),
    ('永康市博亿铝压铸', '', '铝压铸件', ['浙江中坚'],
     '中坚科技招股书披露的永康本地关联采购方（2011 年），2012-10 因清理关联交易注销。',
     '来源D 中新网2014-05引中坚科技招股书', '零部件供应商'),
    ('永康市盛泰动力', '', '油锯消声器、铝提把等配件', ['浙江中坚'],
     '中坚科技招股书披露的永康本地关联采购方（2011 年），后由中坚科技并购。',
     '来源D 中新网2014-05引中坚科技招股书', '零部件供应商'),
    ('永康市辉腾工具配件厂', '', '电动工具配件', ['浙江中坚'],
     '中坚科技招股书披露的永康本地关联采购方（2011 年）。',
     '来源D 中新网2014-05引中坚科技招股书', '零部件供应商'),
]
sup_ids = {}
for nm, code, parts, customers, desc, src, subc in SUPPLIERS:
    sid = add_node(nid('supplier', nm), 'Supplier', nm, '供应商', desc,
                   props=dict(stock=code, parts=parts, source=src))
    sup_ids[nm] = sid
    add_edge(sid, '归属大类', top_ids['供应链'])
    add_edge(sub_ids[('供应链', subc)], '归类', sid)
    for cname in customers:
        cid = _find_node('Company', cname)
        if cid: add_edge(sid, '供货', cid)
    # 供应商 → 已有部件：把供应品类挂到真实部件节点
    for part in ['开关','电子控制器','无刷电机','行星齿轮','齿轮箱']:
        if part in parts:
            pid = _find_node('Part', part)
            if pid: add_edge(sid, '供应部件', pid)

# 永康本地配套商在永康基地设厂
for nm in ['永康市锐能工贸','永康市博亿铝压铸','永康市盛泰动力','永康市辉腾工具配件厂']:
    if nm in sup_ids: add_edge(sup_ids[nm], '配套基地', base_ids['永康基地'])

# 9.9.3 整机厂 / ODM 聚集到基地（挂到已有 Company 节点，不新建重复实体）
for base, comps in [('永康基地', ['浙江中坚','锐奇','浙江博大']),
                    ('启东基地', ['东成集团'])]:
    for cname in comps:
        cid = _find_node('Company', cname)
        if cid: add_edge(base_ids[base], '聚集整机厂', cid)

# 9.9.4 共用供应商（可核实重叠）：至少两家披露供应商共同供货，或跨基地整机厂共用
# 华之杰同时供货东成(启东)与大叶(浙江) => 跨基地共用
_dc = _find_node('Company','东成集团'); _dy = _find_node('Company','宁波大叶')
if _dc and _dy: add_edge(_dc, '共用供应商', _dy)
# 牧田、博世同时由华之杰与夏厦精密供货 => 双供应商重叠
_mk = _find_node('Company','牧田'); _bs = _find_node('Company','Robert Bosch 博世集团')
if _mk and _bs: add_edge(_mk, '共用供应商', _bs)

# ---------------------------------------------------------------- 9.10 集团总部 / 制造基地（对照表为第一真源）
import openpyxl as _oxl
_COMPARE_XLSX = os.path.join(ROOT, '电动工具竞品型号库', '电动工具品牌图谱与型号库对照.xlsx')
_SRC_TABLE = '电动工具品牌图谱与型号库对照.xlsx · 1-集团总表（2026-12-07 核对）'
_wb = _oxl.load_workbook(_COMPARE_XLSX, read_only=True, data_only=True)
_ws = _wb['1-集团总表']
_rows = list(_ws.values)
_wb.close()
_hdr = {str(v).strip(): i for i, v in enumerate(_rows[0])}
GROUP_HQ = {}
for _r in _rows[1:]:
    _nm = _r[_hdr['集团/家族']]
    if not _nm: continue
    GROUP_HQ[str(_nm).strip()] = dict(
        hq=str(_r[_hdr['总部']] or '').strip(),
        revenue=str(_r[_hdr['营业收入（2025）']] or '').strip(),
        share=str(_r[_hdr['营业份额']] or '').strip(),
        scale=str(_r[_hdr['规模']] or '').strip(),
        products=str(_r[_hdr['主要产品']] or '').strip(),
    )
def _norm_hq(s):
    return re.sub(r'[（(][^）)]*[）)]', '', str(s or '')).strip() or '未公开'
# 图中 44 个 Company → 对照表集团名（别名归一；两个「独立品牌」占位节点不挂基地）
COMPANY_GROUP = {
 '巨星科技 GreatStar':'巨星科技 GreatStar', 'Robert Bosch 博世集团':'Robert Bosch 博世集团',
 '格力博':'格力博 Greenworks', '牧田':'Makita 牧田', '东成集团':'东成电动工具',
 '安海':'安海 EINHELL', 'SBD':'Stanley Black & Decker 史丹利百得',
 '泉峰':'Chervon 泉峰控股', 'Stanley Black & Decker':'Stanley Black & Decker 史丹利百得',
 'Stanley Black & Decker 史丹利百得':'Stanley Black & Decker 史丹利百得',
 'TTI':'TTI 创科实业 Techtronic Industries', 'TTI 创科实业 Techtronic Industries':'TTI 创科实业 Techtronic Industries',
 '博世':'Robert Bosch 博世集团', 'Robert Bosch':'Robert Bosch 博世集团',
 '得力集团':'得力工具 Deli Tools', '麦太保':'KKR / HiKOKI 高壹工机',
 '费斯托':'TTS / Festool 费斯托集团', 'KEYSTONE ELECTRICAL (ZHEJIANG) Co., LTD.':'KEYSTONE',
 '泛音':'泛音 FEIN', '浙江博大':'博大 BODA', '高壹工机':'KKR / HiKOKI 高壹工机',
 'KKR / HiKOKI 高壹工机':'KKR / HiKOKI 高壹工机',
 '宝时得':'Positec 宝时得', 'Positec 宝时得':'Positec 宝时得',
 '喜利得':'Hilti 喜利得集团', '浙江中坚':'中坚 TOPSUN', '江苏大艺':'大艺 DAYI',
 '浙江亚特':'亚特电器 YAT', '宁波大叶':'大叶园林设备',
 '锐奇':'锐奇股份 KEN', '锐奇股份 KEN':'锐奇股份 KEN', 'INGCO':'INGCO 集团',
 'Husqvarna':'Husqvarna 富世华集团', 'ITW 伊利诺伊工具':'ITW 伊利诺伊工具',
 'ITW / Paslode':'ITW 伊利诺伊工具', '华丽电器制造有限公司':'华丽电器 HUALI',
 'Apex Tool Group':'Apex Tool Group', 'Vontier / Fortive':'Vontier 文特瑞',
 'Snap-on 实耐宝':'Snap-on 实耐宝', 'Atlas Copco':'Atlas Copco 阿特拉斯·科普柯',
 'Emerson':'Emerson 艾默生电气', 'Emerson 艾默生电气':'Emerson 艾默生电气',
}
hq_bases = {}
def _hq_base(place, source=_SRC_TABLE):
    place = _norm_hq(place)
    if place not in hq_bases:
        bid = add_node(nid('base', place), 'IndustrialBase', place, '总部/基地',
                       f'{place}：集团总部与制造基地',
                       props=dict(kind='总部所在地', location=place, source=source))
        hq_bases[place] = bid
        add_edge(sub_ids[('供应链','产业基地')], '归类', bid)
        add_edge(bid, '归属大类', top_ids['供应链'])
    return hq_bases[place]
def _enrich_base(bid, desc, src):
    n = nodes[bid]
    if n['d'].endswith('集团总部与制造基地'): n['d'] = desc
    elif desc not in n['d']: n['d'] += '；' + desc
    n['p']['kind'] = '总部/制造基地'
    if src not in n['p']['source']: n['p']['source'] += '；' + src
for cname, gname in COMPANY_GROUP.items():
    cid = _find_node('Company', cname)
    if not cid or gname not in GROUP_HQ: continue
    info = GROUP_HQ[gname]
    hq = info['hq']
    if not hq or hq == '未公开': continue
    add_edge(cid, '总部位于', _hq_base(hq))
    _p = nodes[cid]['p']
    _p.update(hq=hq, source=_SRC_TABLE)
    if info['revenue']: _p['revenue_2025'] = info['revenue']
    if info['share']: _p['share_2025'] = info['share']
# 麦太保隶属 KKR/HiKOKI 集团，但自身总部在德国约廷根（联网核实）
_mtb = _find_node('Company','麦太保')
if _mtb:
    _src_mtb = '工机控股/麦太保公开资料（2026-12-23 联网核对）'
    add_edge(_mtb, '总部位于', _hq_base('德国·约廷根', _src_mtb))
    nodes[_mtb]['p'].update(hq='德国·约廷根', source=_src_mtb)
# Vontier / Fortive 合并节点：两条总部边
_vf = _find_node('Company','Vontier / Fortive')
if _vf:
    add_edge(_vf, '总部位于', _hq_base('美国·马萨诸塞州'))
    add_edge(_vf, '总部位于', _hq_base('美国·华盛顿州埃弗雷特'))
    nodes[_vf]['p'].update(hq='美国·马萨诸塞州（Vontier）/ 美国·华盛顿州埃弗雷特（Fortive）', source=_SRC_TABLE)
# 联网核实的制造基地（仅官网/年报/公开披露，逐条标来源）
PLANTS = [
 ('东成总部与主要生产基地，占地35万㎡、建筑39万㎡，位于天汾电动工具产业园',
  '东成集团', ['中国·启东'], '东成官网 dongcheng-tool.com/about/about-us'),
 ('宝时得全球总部及苏州工业园区制造基地，占地11.5万㎡、年产能1000万台',
  'Positec 宝时得', ['中国·苏州'], '宝时得官网 positecgroup.com.cn/about/quality.aspx'),
 ('TTI 在中国的主要制造中心（集团总部香港），另在越南/美国南卡/墨西哥设厂',
  'TTI 创科实业 Techtronic Industries', ['中国·东莞'], 'TTI 年报与行业公开披露（2026-12-23 核对）'),
 ('浙江锐奇全资子公司 KEN TOOLS (THAILAND) 海外生产基地，2024 年逐步投产',
  '锐奇股份 KEN', ['泰国'], '锐奇股份 2024/2025 年度报告摘要（300126）'),
 ('宝时得制造基地之一', 'Positec 宝时得', ['中国·张家港','中国·昆山','越南'],
  '宝时得官网 positecgroup.com.cn/about/index.aspx；昆山基地聚焦商用园林工具'),
 ('泉峰控股扩建中的海外制造基地，面向北美需求', 'Chervon 泉峰控股', ['越南'],
  '泉峰控股公开披露与行业资料（2026-12-23 核对）'),
]
for _desc, _co, _places, _src in PLANTS:
    _cid = _find_node('Company', _co)
    if not _cid: continue
    for _pl in _places:
        _bid = _hq_base(_pl, _src)
        add_edge(_cid, '设厂于', _bid)
        _enrich_base(_bid, _desc, _src)
for _cluster, _city in [('启东基地','中国·启东'), ('永康基地','中国·浙江')]:
    if _cluster in base_ids and _city in hq_bases:
        add_edge(base_ids[_cluster], '位于', hq_bases[_city])

# 9.10.2 失效案例 → 失效模式（依据案例 cause / item / avoid 文本实证映射，不强行全连）
FAILURE_MODE_KW = {
 '碳刷磨损过度/弹簧压力衰减导致换向火花': ['碳刷','换向火花','火花等级','弹簧压力'],
 '换向器沟槽/云母突出/片间短路': ['换向器','云母','片间短路','沟槽'],
 '霍尔传感器失效/换相错序': ['霍尔','换相错序','换相'],
 '功率 MOSFET 过热击穿/导通电阻上升': ['MOSFET','功率器件','导通电阻','功率管'],
 '锂电芯热失控蔓延/BMS 保护失效': ['热失控','BMS','电芯','电池包保护'],
 '行星齿轮润滑脂劣化/轴承早期失效': ['行星齿轮','齿轮箱','润滑脂','轴承'],
 '绝缘老化/爬电起痕导致介电强度失败': ['绝缘老化','爬电','起痕','介电强度','绝缘击穿'],
 '防尘密封圈破损导致粉尘侵入': ['密封圈','粉尘侵入','防尘','IP防护'],
 'ESD 导致控制器复位/误启动': ['ESD','静电','误启动','控制器复位'],
 '夹头自锁机构失效导致工作头脱落': ['夹头','自锁','工作头脱落'],
}
mode_ids = {n['n']: i for i, n in nodes.items() if n['t'] == 'FailureMode'}
_fc_matched = 0
for i, n in list(nodes.items()):
    if n['t'] != 'FailureCase': continue
    _p = n.get('p', {})
    _txt = ' '.join([n['n'], n.get('d',''), str(_p.get('cause','')), str(_p.get('item','')), str(_p.get('avoid',''))])
    _hit = False
    for _mode, _kws in FAILURE_MODE_KW.items():
        if _mode in mode_ids and any(_k in _txt for _k in _kws):
            add_edge(i, '属于失效模式', mode_ids[_mode]); _hit = True
    if _hit: _fc_matched += 1
print('失效案例命中失效模式:', _fc_matched)

# 9.10.3 认证链路（认证依据 / 认证试验，仅按公开认证标准适用范围整理）
cert_ids = {n['n']: i for i, n in nodes.items() if n['t']=='Standard' and n['c']=='认证'}
std_nodes = [(i, n['n']) for i, n in nodes.items() if n['t']=='Standard' and n['c']!='认证']
CERT_STD_PAT = {
 '3C 认证': r'^(?:GB(?:/T)?\s*(?:3883|4343|4706))',
 'CE 认证': r'^(?:EN\s*(?:62841|60745|55014|61000)|IEC\s*(?:62841|60745)|CISPR\s*14)',
}
for _cname, _pat in CERT_STD_PAT.items():
    if _cname not in cert_ids: continue
    _cid = cert_ids[_cname]
    nodes[_cid]['p']['source'] = '依据公开认证目录与标准适用范围整理（2026-12-23）'
    for _sid, _snm in std_nodes[:]:
        if re.search(_pat, _snm, re.I): add_edge(_cid, '认证依据', _sid)
    for _tid, _tn in nodes.items():
        if _tn['t'] != 'TestCase': continue
        _s = ' '.join([str(_tn['p'].get('std','')), str(_tn['p'].get('std_version',''))])
        if re.search(_pat, _s.strip(), re.I): add_edge(_cid, '认证试验', _tid)

# ---------------------------------------------------------------- 9.11 company/power-tool-knowledgeBase 增量（测试方案/条款限值/合规流程/品牌官网/外校）
DEPLOY_KB = os.path.join(os.path.dirname(os.path.dirname(ROOT)), 'company', 'power-tool-knowledgeBase')
def _load_deploy_js(rel, var):
    s = open(os.path.join(DEPLOY_KB, rel), encoding='utf-8').read()
    m = re.search(re.escape(var) + r'\s*=\s*', s)
    i = m.end() if m else 0
    j = min(p for p in (s.find('{', i), s.find('[', i)) if p >= 0)
    return json.JSONDecoder().raw_decode(s[j:])[0]
_SRC_SOL = 'power-tool-knowledgeBase/methods/data/solutions.js'
sol_data = _load_deploy_js('methods/data/solutions.js', 'window.KB.solutions')

# 9.11.1 8 步合规测试流程 + 不适用条款说明
step_ids = []
for st in sol_data.get('flow', []):
    sid = add_node(nid('pstep', st['name']), 'ProcessStep', st['name'], '测试流程',
                   st.get('content',''), props=dict(step=st.get('step',''), source=_SRC_SOL))
    add_edge(sub_ids[('安全','测试流程')], '归类', sid)
    add_edge(sid, '归属大类', top_ids['安全'])
    step_ids.append(sid)
for a, b in zip(step_ids, step_ids[1:]): add_edge(a, '下一步', b)
if len(step_ids) > 1 and sol_data.get('not_applicable'):
    _na = '；'.join(x['content'] for x in sol_data['not_applicable'])
    nodes[step_ids[1]]['d'] += '；' + _na
    nodes[step_ids[1]]['p']['not_applicable'] = _na

# 9.11.2 4 套测试方案 → 标准 / 试验项 / 条款限值 / 用例
testitem_ids = {n['n']: i for i, n in nodes.items() if n['t']=='TestItem'}
clause_ids = {}
case_by_src = {n['p'].get('source_id'): i for i, n in nodes.items()
               if n['t']=='TestCase' and n['p'].get('source_id')}
std_nodes_all = [(i, n['n']) for i, n in nodes.items() if n['t']=='Standard']
for sol in sol_data.get('solutions', []):
    code = sol['code']
    sid = add_node(nid('solution', code), 'TestSolution', code + ' 测试方案', '测试方案', sol.get('scope',''),
                   props=dict(code=code, name=sol.get('name',''), scope=sol.get('scope',''), source=_SRC_SOL))
    add_edge(sub_ids[('安全','测试方案')], '归类', sid)
    add_edge(sid, '归属大类', top_ids['安全'])
    _nk = norm_std_key(code)
    _yr = (re.search(r'-(\d{4})$', _nk) or [None, ''])[1]
    _base = re.sub(r'-\d{4}$', '', _nk).replace('GB/T', 'GB')
    for _sid, _sn in std_nodes_all:
        _snk = norm_std_key(_sn)
        _syr = (re.search(r'-(\d{4})$', _snk) or [None, ''])[1]
        if _yr and _syr and _yr != _syr: continue
        if re.sub(r'-\d{4}$', '', _snk).replace('GB/T', 'GB') == _base:
            add_edge(sid, '依据标准', _sid); break
    for it in sol.get('items', []):
        iname = it['name']
        tid = testitem_ids.get(iname)
        if not tid:
            tid = add_node(nid('testitem', iname), 'TestItem', iname, '试验项目', it.get('desc',''),
                           props=dict(source=_SRC_SOL))
            testitem_ids[iname] = tid
            add_edge(sub_ids[('安全','试验项目')], '归类', tid)
            add_edge(tid, '归属大类', top_ids['安全'])
        add_edge(sid, '涵盖试验', tid)
        if it.get('judgement'):
            _p = nodes[tid]['p']
            _p['judgement'] = (str(_p.get('judgement','')) + '；' + it['judgement']).strip('；')
        if it.get('equipment'):
            nodes[tid]['p']['required_equipment'] = '；'.join(it['equipment'])
        for cl in it.get('clauses', []):
            ckey = cl['clause']
            cid = clause_ids.get(ckey)
            if not cid:
                cid = add_node(nid('clause', ckey), 'Clause', ckey, '标准条款', cl.get('limit',''),
                               props=dict(clause=ckey, limit=cl.get('limit',''), source=_SRC_SOL))
                clause_ids[ckey] = cid
                add_edge(sub_ids[('安全','标准条款')], '归类', cid)
                add_edge(cid, '归属大类', top_ids['安全'])
            add_edge(tid, '包含条款', cid)
        for cs in it.get('cases', []):
            if cs.get('source_id') in case_by_src:
                add_edge(tid, '涵盖用例', case_by_src[cs['source_id']])

# 9.11.3 30 个重点品牌官网 / 简介 / 官方商城（补属性，不新增品牌）
brands_site = _load_deploy_js('assets/data/brands.js', 'window.BRANDS')
brand_by_name = {}
for i, n in nodes.items():
    if n['t']=='Brand':
        brand_by_name[n['n']] = i
        if n['p'].get('en'): brand_by_name[n['p']['en']] = i
_bm = 0
for b in brands_site:
    tgt = None
    for k in [b.get('brand',''), b.get('brand_en','')]:
        if k and k in brand_by_name: tgt = brand_by_name[k]; break
    if not tgt and b.get('brand'):
        cands = [i for nm, i in brand_by_name.items()
                 if nodes[i]['t']=='Brand' and nm.startswith(b['brand'])]
        if len(cands)==1: tgt = cands[0]
    if not tgt: continue
    _p = nodes[tgt]['p']
    if b.get('website'): _p['website'] = b['website']
    if b.get('intro'): _p['intro'] = b['intro']
    if b.get('mall'): _p['mall'] = b['mall']
    _bm += 1
print('品牌官网/简介补齐:', _bm)

# 9.11.4 19 台外校设备标记（按 code 精确匹配现有 125 台设备，不新增实体）
eq_by_code = {n['p'].get('code'): i for i, n in nodes.items()
              if n['t']=='Equipment' and n['p'].get('code')}
eq_data = _load_deploy_js('equipment/data/equipment.js', 'window.KB.equipment')
_cm = 0
for c in eq_data.get('calibs', []):
    if c.get('code') in eq_by_code:
        _p = nodes[eq_by_code[c['code']]]['p']
        _p['external_calib'] = '是'
        if c.get('notice'): _p['calib_notice'] = c['notice']
        if c.get('month'): _p['calib_month'] = c['month']
        _cm += 1
print('设备外校标记:', _cm)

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

meta = dict(name='电动工具知识图谱', build='2026-12-23',
            source='电动工具知识库六库 + 集团品牌图谱对照表 + 技术知识层(联网核对)',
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
