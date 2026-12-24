# -*- coding: utf-8 -*-
"""产业全景层：单父规范层级树 + 部门视角入口 + 重述实体收敛。

被 build_graph.py 在输出前调用。设计口径（2026-12-23）：
1) 六库只是起步参考，图谱按「电动工具全产业」组织：13 个实体大类 + 10 个部门视角；
2) 层级唯一：每个节点有且只有一个父节点，全部层级边统一为「层级」，
   删除「归属大类 / 重复归类 / 重复细分 / 涵盖大类」等重述边，实现大类→中类→小类→实体→实例逐级下钻；
3) 跨维度语义（供货、适用、共用供应商、竞品、依据标准等）保留为关联边，不混进层级下钻；
4) 每个部门有独立入口、可点击探索路线与提问；人事视角从品牌/集团/基地/技术方向反推人才线索，
   只用公开可核实事实，不臆造员工姓名、薪酬或招聘信息。
"""
import hashlib
from collections import defaultdict, Counter

SRC_TABLE = '电动工具品牌图谱与型号库对照.xlsx · 1-集团总表（2026-12-07 核对）'
SRC_PAT = '国家知识产权局公开专利（CN201164984Y / CN115592600B / CN203418508U / CN2487504Y / CN201048489Y）'

def nid(t, key):
    return t + ':' + hashlib.md5(str(key).encode('utf-8')).hexdigest()[:10]


def apply(nodes, edges):
    """原地修改 nodes{id:node} 与 edges[{s,r,t}]，返回统计信息。"""
    info = {}

    # ---------------------------------------------------------------- 1. 重述实体收敛
    # 同一集团在对照表/联网增补中以中英文简称重复落图，合并到信息最全的节点
    CANON_COMPANY = {
        'SBD': 'Stanley Black & Decker 史丹利百得',
        'Stanley Black & Decker': 'Stanley Black & Decker 史丹利百得',
        'TTI': 'TTI 创科实业 Techtronic Industries',
        '博世': 'Robert Bosch 博世集团',
        'Robert Bosch': 'Robert Bosch 博世集团',
        '宝时得': 'Positec 宝时得',
        '锐奇': '锐奇股份 KEN',
        '高壹工机': 'KKR / HiKOKI 高壹工机',
        'Emerson': 'Emerson 艾默生电气',
        'ITW / Paslode': 'ITW 伊利诺伊工具',
        '独立品牌': '独立品牌（未集团化）',
    }
    by_name = defaultdict(list)
    for i, n in nodes.items():
        by_name[(n['t'], n['n'])].append(i)

    def pick(t, name):
        ids = by_name.get((t, name), [])
        return ids[0] if ids else None

    merged = []
    for alias, canon in CANON_COMPANY.items():
        src, dst = pick('Company', alias), pick('Company', canon)
        if not src or not dst or src == dst:
            continue
        for k, v in nodes[src].get('p', {}).items():
            nodes[dst].setdefault('p', {}).setdefault(k, v)
        nodes[dst].setdefault('p', {})['alias'] = (nodes[dst]['p'].get('alias', '') + ' ' + alias).strip()
        for e in edges:
            if e['s'] == src: e['s'] = dst
            if e['t'] == src: e['t'] = dst
        nodes.pop(src, None)
        merged.append((alias, canon))
    # 子品牌与既有品牌重述（同实体的两种叫法）
    for sub_name, brand_name in [('Milwaukee 米沃奇', 'Milwaukee 美沃奇'),
                                 ('DEVON 大有', '大有'),
                                 ('东成', '东成 DongCheng'),
                                 ('KEN 锐奇', '锐奇')]:
        src, dst = pick('SubBrand', sub_name), pick('Brand', brand_name)
        if not src or not dst:
            continue
        nodes[dst].setdefault('p', {})['alias'] = (nodes[dst]['p'].get('alias', '') + ' ' + sub_name).strip()
        for e in edges:
            if e['s'] == src: e['s'] = dst
            if e['t'] == src: e['t'] = dst
        nodes.pop(src, None)
        merged.append((sub_name + '(子品牌)', brand_name))
    # 同名品牌别名互链（不合并，避免丢失 19660 型号边）
    b1, b2 = pick('Brand', 'dongcheng'), pick('Brand', '东成 DongCheng')
    if b1 and b2:
        edges.append(dict(s=b1, r='同品牌别名', t=b2))
        edges.append(dict(s=b2, r='同品牌别名', t=b1))
    info['merged_aliases'] = merged
    info['removed_aliases'] = len(merged)

    # ---------------------------------------------------------------- 2. 补齐产业大类与层级缺口子类目
    def add_node(t, name, cat, desc, props=None):
        i = nid(t, name)
        if i not in nodes:
            nodes[i] = dict(id=i, t=t, n=name, c=cat, d=desc, p=props or {}, img='')
        elif props:
            nodes[i]['p'].update(props)
        return i

    def add_edge(s, r, t):
        if s and t and s != t:
            edges.append(dict(s=s, r=r, t=t))

    root = next((i for i, n in nodes.items() if n['t'] == 'Root'), None)
    if not root:
        root = add_node('Root', '电动工具', '根目录', '电动工具全产业知识图谱')
    old_tops = {n['n']: i for i, n in nodes.items() if n['t'] == 'TopCategory'}
    TOP_NAMES = [
        '产品', '结构', '功能', '材料', '集团品牌', '标准', '安全', '工艺',
        '供应链', '使用与维护', '市场', '专利与知识产权', '组织与人才',
    ]
    TOP_DESC = {
        '专利与知识产权': '公开专利线索、结构/工艺保护方向与技术壁垒',
        '组织与人才': '按品牌/集团/基地/技术方向反推的岗位与人才探索线索',
    }
    top_ids = {}
    for name in TOP_NAMES:
        i = old_tops.get(name) or add_node('TopCategory', name, '顶层类目',
                                           TOP_DESC.get(name, f'电动工具产业 · {name}'))
        top_ids[name] = i
        nodes[i]['t'] = 'TopCategory'
        nodes[i]['c'] = '顶层类目'
        nodes[i]['d'] = TOP_DESC.get(name, nodes[i].get('d', f'电动工具产业 · {name}'))
    # 旧的空壳 TopCategory 若不在新清单则删除
    for name, i in old_tops.items():
        if name not in TOP_NAMES:
            nodes.pop(i, None)

    # 补齐层级缺口子类目（大类→中类→小类→实体）
    NEW_SUBS = [
        ('结构', '组成系统', '外壳与结构、动力、传动、控制、工作头与附件六大组成'),
        ('结构', '运动方式', '旋转、往复、冲击、摆动、复合运动'),
        ('结构', '动力源', '市电、锂电池包、交流/直流等动力形式'),
        ('功能', '技术原理', '电磁转换、行星传动、无刷驱动、冲击等原理'),
        ('安全', '知识点', '安规 / EMC / 可靠性知识点领域与具体知识点'),
        ('供应链', '人才聚集地', '产业带与集团总部/制造基地（人才地理线索）'),
        ('专利与知识产权', '公开专利线索', '已引用的国家知识产权局公开专利'),
        ('专利与知识产权', '保护方向', '结构、传动、控制、工艺与附件的专利布局方向'),
        ('组织与人才', '岗位方向', '按技术/工艺/质量/供应链/品牌映射的岗位探索方向'),
        ('组织与人才', '人才线索说明', '基于公开可核实事实的人才探索口径'),
    ]
    sub_by_key = {}
    for i, n in nodes.items():
        if n['t'] == 'SubCategory':
            top = (n.get('d') or '').split(' → ')[0]
            if top in TOP_NAMES:
                sub_by_key[(top, n['n'])] = i
    for top, name, desc in NEW_SUBS:
        key = (top, name)
        if key not in sub_by_key:
            sub_by_key[key] = add_node('SubCategory', name, '子类目', f'{top} → {name}：{desc}')
            nodes[sub_by_key[key]]['d'] = f'{top} → {name}：{desc}'
    sub_ids = sub_by_key

    # ---------------------------------------------------------------- 3. 单父规范层级树
    # 旧层级边全部作废，按唯一父节点重建「层级」边
    HIER_OLD = {'涵盖大类', '细分', '归类', '归属大类'}
    old_out = defaultdict(list)
    old_in = defaultdict(list)
    for e in edges:
        old_out[e['s']].append(e)
        old_in[e['t']].append(e)
    edges[:] = [e for e in edges if e['r'] not in HIER_OLD and e['s'] in nodes and e['t'] in nodes]

    parent = {}
    rel_to_parent = {}
    for name, i in top_ids.items():
        parent[i] = root
        rel_to_parent[i] = '层级'
    for (top, name), i in sub_ids.items():
        if top in top_ids:
            parent[i] = top_ids[top]
            rel_to_parent[i] = '层级'

    # 标准系列（GB 3883 系列等）挂在 国家标准 / 国际标准 之下，形成三级类目
    for i, n in nodes.items():
        if n['t'] == 'SubCategory' and n.get('c') == '标准系列':
            for e in old_out.get(i, []):
                pass
            for e in old_in.get(i, []):
                if e['s'] != root:
                    parent[i] = e['s']
                    break

    # 已有归类的实体：先按「归属大类一致 + 最具体子类目优先」选唯一父节点
    def best_existing(i):
        cands = []
        for e in old_out.get(i, []):
            if e['r'] == '归类' and e['t'] in sub_ids and e['t'] != i:
                cands.append(e['t'])
        if not cands:
            return None
        # 子类目深度优先（标准系列 > 国家标准），再按名称稳定排序
        def depth(s):
            d, cur = 0, s
            while cur in parent and d < 6:
                d += 1
                cur = parent[cur]
            return d
        return sorted(cands, key=lambda s: (-depth(s), s))[0]

    by_type = defaultdict(list)
    for i, n in nodes.items():
        by_type[n['t']].append(i)

    # 类型 → 默认子类目（无既有归类时兜底）
    TYPE_SUB = {
        'Part': ('产品', '部件'), 'ProductVariety': ('产品', '整机'),
        'Accessory': ('产品', '配件耗材'), 'MeasuringTool': ('产品', '测量工具'),
        'PartGroup': ('结构', '组成系统'), 'Motion': ('结构', '运动方式'),
        'PowerSource': ('结构', '动力源'), 'SafetyClass': ('结构', '绝缘结构'),
        'StructuralForm': ('结构', '结构形式'), 'Transmission': ('结构', '传动方式'),
        'ProtectionStructure': ('结构', '防护结构'), 'ErgonomicFeature': ('结构', '人机与外观'),
        'Function': ('功能', '作业功能'), 'Principle': ('功能', '技术原理'),
        'Property': ('功能', '功能参数'), 'ControlFeature': ('功能', '控制功能'),
        'Brand': ('集团品牌', '品牌'), 'Company': ('集团品牌', '集团母公司'),
        'SubBrand': ('集团品牌', '子品牌'),
        'TestItem': ('安全', '试验项目'), 'TestSolution': ('安全', '测试方案'),
        'Clause': ('安全', '标准条款'), 'ProcessStep': ('安全', '测试流程'),
        'TestModel': ('安全', '受试机型'), 'FailureCase': ('安全', '事故案例'),
        'FailureMode': ('使用与维护', '故障现象'), 'HazardType': ('安全', '危险类型'),
        'ProtectionReq': ('安全', '防护要求'), 'KPDomain': ('安全', '知识点'),
        'Equipment': ('工艺', '检测工艺'), 'EqCategory': ('工艺', '检测工艺'),
        'ManufacturingProcess': ('工艺', '制造工艺'), 'AssemblyProcess': ('工艺', '装配工艺'),
        'SurfaceProcess': ('工艺', '表面处理工艺'),
        'IndustrialBase': ('供应链', '产业基地'), 'Supplier': ('供应链', '零部件供应商'),
        'OEMFactory': ('供应链', '代工厂'), 'SalesChannel': ('供应链', '销售渠道'),
        'UseDomain': ('使用与维护', '应用场景'), 'WorkEnvironment': ('使用与维护', '作业环境'),
        'OperationStep': ('使用与维护', '操作步骤'), 'MaintenanceAction': ('使用与维护', '维护保养'),
        'RepairPlan': ('使用与维护', '维修方案'), 'ServiceLife': ('使用与维护', '使用寿命'),
        'DemandTier': ('市场', '需求层级'), 'CompetitorPair': ('市场', '竞品'),
    }
    for i, n in nodes.items():
        if i in parent or n['t'] in ('Root', 'TopCategory', 'SubCategory', 'Perspective'):
            continue
        t = n['t']
        p = None
        if t == 'Model':
            # 大类→整机→品类(Category)→型号
            for e in old_out.get(i, []):
                if e['r'] == '属于品类' and e['t'] in nodes:
                    p = e['t']; break
            if not p: p = sub_ids.get(('产品', '整机'))
        elif t == 'KnowledgePoint':
            # 大类→知识点→知识点领域→具体知识点
            for e in old_in.get(i, []):
                if e['r'] == '包含知识点' and nodes[e['s']]['t'] == 'KPDomain':
                    p = e['s']; break
            if not p: p = sub_ids.get(('安全', '知识点'))
        elif t == 'TestCase':
            for e in old_out.get(i, []):
                if e['r'] == '属于测试项目' and e['t'] in nodes:
                    p = e['t']; break
            if not p: p = sub_ids.get(('安全', '试验项目'))
        elif t == 'Equipment':
            for e in old_in.get(i, []):
                if e['r'] == '包含设备' and nodes[e['s']]['t'] == 'EqCategory':
                    p = e['s']; break
            if not p: p = sub_ids.get(('工艺', '检测工艺'))
        elif t == 'Standard':
            # 标准系列优先，其次按标准号/属性判定归属，避免多父
            p = best_existing(i)
            if not p:
                name = n['n']
                cat = (n.get('p') or {}).get('cat', '')
                if name.startswith(('QJFF', 'QT')) or cat == '企业标准':
                    p = sub_ids.get(('标准', '企业标准'))
                elif name.startswith('JB'):
                    p = sub_ids.get(('标准', '行业标准'))
                elif '认证' in name or 'CE' in name or '3C' in name:
                    p = sub_ids.get(('标准', '认证'))
                elif name.startswith(('IEC', 'EN', 'ISO', 'CISPR', 'UL')) or cat == '国际标准':
                    p = sub_ids.get(('标准', '国际标准'))
                else:
                    p = sub_ids.get(('标准', '国家标准'))
        elif t == 'Material':
            p = best_existing(i)
            if not p:
                c = n.get('c', '')
                p = sub_ids.get(('材料', c)) if ('材料', c) in sub_ids else sub_ids.get(('材料', '工程塑料'))
        elif t == 'Category':
            p = sub_ids.get(('产品', '整机'))
        elif t == 'Supplier':
            p = best_existing(i) or sub_ids.get(('供应链', '零部件供应商'))
        else:
            p = best_existing(i)
            if not p and t in TYPE_SUB:
                p = sub_ids.get(TYPE_SUB[t])
            if not p:
                p = sub_ids.get(('市场', '竞品'))
        if p and p != i:
            parent[i] = p
            rel_to_parent[i] = '层级'

    # ---------------------------------------------------------------- 3.6 消除空壳/重述类目，补齐品类与标准系列层级
    # (1) 5 个产品工具品种子类目与「功能→作业功能」重述，删除并把语义边改指到新品类子类目
    REDIR_SUB = {
        ('产品', '钻孔工具'): ('产品', '钻孔类工具'),
        ('产品', '切割工具'): ('产品', '切割类工具'),
        ('产品', '磨削工具'): ('产品', '打磨抛光类工具'),
        ('产品', '紧固工具'): ('产品', '紧固类工具'),
        ('产品', '园林工具'): ('产品', '园林类工具'),
        ('供应链', '人才聚集地'): ('供应链', '产业基地'),
    }
    for old_key in REDIR_SUB:
        oid = sub_ids.get(old_key)
        if oid and oid in nodes:
            new_key = REDIR_SUB[old_key]
            if new_key not in sub_ids:
                sub_ids[new_key] = add_node('SubCategory', new_key[1], '子类目',
                                            f'{new_key[0]} → {new_key[1]}')
                parent[sub_ids[new_key]] = sub_ids.get((old_key[0], '整机')) or top_ids[new_key[0]]
            nid_new = sub_ids[new_key]
            for e in edges:
                if e['s'] == oid: e['s'] = nid_new
                if e['t'] == oid: e['t'] = nid_new
            nodes.pop(oid, None); parent.pop(oid, None); sub_ids.pop(old_key, None)

    # (2) 产品→整机 下按 11 个品类建子类目，Category 实体归入对应品类，型号继续挂 Category
    CAT_SUB = {
        '钻孔类': '钻孔类工具', '切割类': '切割类工具', '打磨抛光类': '打磨抛光类工具',
        '紧固类': '紧固类工具', '园林类': '园林类工具', '刨铣类': '刨铣类工具',
        '清洁类': '清洁类工具', '电池与充电': '电池与充电类', '配件附件': '配件附件类',
        '其他作业类': '其他作业类', '其他': '其他工具',
    }
    for cat_id in by_type.get('Category', []):
        cn = nodes[cat_id]['n']
        sname = CAT_SUB.get(cn, cn + '工具')
        key = ('产品', sname)
        if key not in sub_ids:
            sid = add_node('SubCategory', sname, '子类目', f'产品 → 整机 → {sname}')
            sub_ids[key] = sid
            parent[sid] = sub_ids[('产品', '整机')]
        parent[cat_id] = sub_ids[key]

    # (3) 8 个标准系列提升到「标准」大类下，并把对应标准号归入系列（单父，恢复 标准→系列→具体标准 链）
    SERIES_PAT = [
        ('GB 3883 系列', ('GB3883',)), ('GB 4343 系列', ('GB4343',)),
        ('GB 4706 系列', ('GB4706',)), ('IEC 62841 系列', ('IEC62841', 'EN62841')),
        ('IEC 60745 系列', ('IEC60745', 'EN60745')), ('IEC 61000 系列', ('IEC61000', 'EN61000')),
        ('CISPR 系列', ('CISPR',)), ('UL 工具系列', ('UL',)),
    ]
    for sname, prefixes in SERIES_PAT:
        sid = next((i for i, n in nodes.items()
                    if n['t'] == 'SubCategory' and n.get('c') == '标准系列' and n['n'] == sname), None)
        if not sid: continue
        parent[sid] = top_ids['标准']
        for st_id in by_type.get('Standard', []):
            key = nodes[st_id]['n'].upper().replace('/', '').replace(' ', '')
            if key.startswith(prefixes):
                parent[st_id] = sid

    # 打破潜在环 + 计算层级等级（自顶向下）
    level = {}
    def calc_level(i, stack):
        if i in level: return level[i]
        if i in stack: return 99
        pi = parent.get(i)
        if pi is None:
            level[i] = 0
            return 0
        stack.add(i)
        lv = calc_level(pi, stack) + 1
        stack.remove(i)
        level[i] = lv
        return lv
    for i in list(nodes):
        calc_level(i, set())
    cycles = [i for i, lv in level.items() if lv >= 99]
    for i in cycles:
        parent.pop(i, None)
        level[i] = 1
    for i in cycles:
        parent[i] = root
        level[i] = 1

    # 每个节点只有一个层级父节点
    hier_edges = [dict(s=pi, r='层级', t=i) for i, pi in parent.items() if pi in nodes]
    edges.extend(hier_edges)

    # 顶层大类归属写入属性（替代 5611 条重述的「归属大类」边）
    top_of = {}
    def top_for(i, seen=None):
        if i in top_of: return top_of[i]
        seen = seen or set()
        if i in seen: return ''
        seen.add(i)
        pi = parent.get(i)
        if pi is None: return ''
        if nodes[pi]['t'] == 'TopCategory':
            top_of[i] = nodes[pi]['n']
            return top_of[i]
        res = top_for(pi, seen)
        top_of[i] = res
        return res
    for i, n in nodes.items():
        if n['t'] == 'TopCategory':
            top_of[i] = n['n']
    for i in list(nodes):
        top_for(i)
    for i, n in nodes.items():
        n['p']['hier_level'] = level.get(i, 0)
        n['p']['hier_top'] = top_of.get(i, '')
        if i in parent and parent[i] in nodes:
            n['p']['hier_parent'] = nodes[parent[i]]['n']
    info['hier_edges'] = len(hier_edges)
    info['cycles_broken'] = len(cycles)
    info['level_dist'] = dict(sorted(Counter(level.get(i, 0) for i in nodes).items()))

    # ---------------------------------------------------------------- 4. 专利线索与岗位方向
    PATENTS = [
        ('CN201164984Y', '冲击扳手冲击机构（凸轮轴/打击块/冲击弹簧/扭矩调节环）', ['凸轮轴', '打击块', '冲击弹簧', '扭矩调节环']),
        ('CN115592600B', '电动工具减振与辅助手柄结构', ['减振件', '辅助手柄']),
        ('CN203418508U', '电动工具弹性联接与飞轮缓冲结构', ['弹性联接件']),
        ('CN2487504Y', '电动工具手柄与机壳连接结构', ['辅助手柄', '散热风扇']),
        ('CN201048489Y', '冲击类电动工具工作头与传动机构', ['凸轮轴', '打击块']),
    ]
    patent_ids = []
    for code, title, parts in PATENTS:
        pid = add_node('PatentClue', code, '公开专利线索',
                       f'{title}；来源：{SRC_PAT}', {'patent': code, 'source': SRC_PAT})
        parent[pid] = sub_ids[('专利与知识产权', '公开专利线索')]
        nodes[pid]['p'].update(hier_level=level.get(parent[pid], 2) + 1,
                               hier_top='专利与知识产权', hier_parent=title)
        patent_ids.append(pid)
        for pn in parts:
            for q in by_type.get('Part', []):
                if nodes[q]['n'] == pn:
                    add_edge(pid, '涉及部件', q)
                    break
    for d in ['结构创新', '传动与冲击机构', '无刷与智能控制', '电池包与充电', '工艺与装配', '附件与工作头']:
        did = add_node('PatentDirection', d, '专利保护方向',
                       f'电动工具专利布局方向：{d}；与图谱部件/工艺节点关联供检索',
                       {'source': SRC_PAT})
        parent[did] = sub_ids[('专利与知识产权', '保护方向')]
        nodes[did]['p'].update(hier_level=3, hier_top='专利与知识产权',
                               hier_parent='保护方向')

    TALENT_ROLES = [
        ('无刷电机与驱动研发', '对应 定子/绕组/无刷控制/控制器与电机原理', ['定子', '绕组', '控制器'], ('功能', '技术原理')),
        ('BMS 与电池包研发', '对应 电池包/锂电芯/充电器与电池安全标准', ['电池包', '电池包与充电器'], ('标准', '认证')),
        ('结构与传动设计', '对应 齿轮箱/传动轴/行星齿轮/凸轮轴与结构形式', ['齿轮箱', '传动轴', '凸轮轴'], ('结构', '传动方式')),
        ('安规与 EMC 工程', '对应 GB 3883 / GB 4343、温升/耐压/ESD 试验与认证', ['温升', '耐压'], ('安全', '试验项目')),
        ('质量与可靠性工程', '对应 失效模式/失效案例/测试项目与受试机型', [], ('安全', '事故案例')),
        ('压铸/注塑/表面处理工艺', '对应 铝合金压铸/注塑/镀锌/发黑与设备工装', [], ('工艺', '制造工艺')),
        ('供应链与采购', '对应 供应商/共用供应商/产业基地/代工厂', [], ('供应链', '零部件供应商')),
        ('品牌与渠道营销', '对应 集团/品牌/子品牌/需求层级/销售渠道', [], ('供应链', '销售渠道')),
        ('售后与技术服务', '对应 作业环境/维护保养/维修方案/使用寿命', [], ('使用与维护', '维修方案')),
    ]
    talent_ids = []
    for title, desc, part_names, subkey in TALENT_ROLES:
        tid = add_node('TalentRole', title, '岗位方向',
                       f'{desc}。岗位方向为基于图谱技术/工艺/业务节点的探索线索，非招聘或人员信息。',
                       {'source': '图谱技术/工艺/业务节点映射（岗位方向线索，非招聘信息）'})
        parent[tid] = sub_ids[('组织与人才', '岗位方向')]
        nodes[tid]['p'].update(hier_level=3, hier_top='组织与人才', hier_parent='岗位方向')
        talent_ids.append(tid)
        for pn in part_names:
            for q in by_type.get('Part', []) + by_type.get('Accessory', []):
                if nodes[q]['n'] == pn:
                    add_edge(tid, '对应岗位方向', q)
                    break
        sk = sub_ids.get(subkey)
        if sk:
            add_edge(tid, '对应岗位方向', sk)
    note = add_node('TalentNote', '人才探索口径', '人才线索说明',
                    '按「品牌 → 集团 → 总部/制造基地 → 技术/工艺/质量方向 → 同基地/同供应商/竞品企业」反推可关注的人才来源范围；'
                    '只使用公开可核实的集团、基地、产品与供应商事实，不含员工姓名、人数、薪酬或招聘信息。',
                    {'source': SRC_TABLE})
    parent[note] = sub_ids[('组织与人才', '人才线索说明')]
    nodes[note]['p'].update(hier_level=3, hier_top='组织与人才', hier_parent='人才线索说明')

    # ---------------------------------------------------------------- 4.5 跨大类语义编织
    # 「专利与知识产权」「组织与人才」不是挂在根上的孤岛：按公开可核实事实连到产品/结构/功能/
    # 材料/标准/安全/工艺/供应链/集团品牌/市场/使用与维护，确保 13 大类之间真实互通
    def find_one(name, types=None):
        for i, n in nodes.items():
            if n['n'] == name and (types is None or n['t'] in types):
                return i
        return None
    def link(src_id, rel, name, types=None):
        dst = find_one(name, types)
        if src_id and dst:
            add_edge(src_id, rel, dst)

    PAT_DIR_LINKS = {
        '结构创新': ['外壳与结构', '结构形式', '防护结构', '人机与外观', '绝缘结构', 'GB/T 3883.1'],
        '传动与冲击机构': ['传动方式', '运动方式', '齿轮箱', '凸轮轴', '打击块', '冲击弹簧',
                           '扭矩调节环', '齿轮传动原理', '冲击能量原理'],
        '无刷与智能控制': ['无刷控制', '调速', '软启动', '控制器', '定子', '绕组',
                           '电子换向原理（六步换相/FOC）', '电子调速原理', '控制功能'],
        '电池包与充电': ['电池包', '电池包与充电器', 'GB 31241-2022',
                         '锂电池热失控与 BMS 保护原理', '电池材料'],
        '工艺与装配': ['高压压铸 HPDC', '自动绕线', '扭矩控制螺丝拧紧', '粉末喷涂', '检测工艺'],
        '附件与工作头': ['麻花钻与凿子', '木工硬质合金圆锯片', '树脂切割砂轮与钹形砂轮',
                         'GB 2494-2014', '配件耗材'],
    }
    PAT_CLUE_DIR = {
        'CN201164984Y': '传动与冲击机构', 'CN115592600B': '结构创新',
        'CN203418508U': '结构创新', 'CN2487504Y': '结构创新',
        'CN201048489Y': '传动与冲击机构',
    }
    for d, names in PAT_DIR_LINKS.items():
        did = find_one(d, ('PatentDirection',))
        for nm in names:
            link(did, '对应保护方向', nm)
    for code, d in PAT_CLUE_DIR.items():
        link(find_one(code, ('PatentClue',)), '涉及保护方向', d, ('PatentDirection',))

    TALENT_LINKS = {
        '无刷电机与驱动研发': {
            '对应岗位方向': ['定子', '绕组', '控制器', '无刷控制', '电磁驱动原理',
                             '电子换向原理（六步换相/FOC）', '功能', '技术原理'],
            '可关注组织': ['苏州华之杰电讯股份有限公司', 'Robert Bosch 博世集团',
                           '牧田', '泉峰', '浙江夏厦精密制造股份有限公司'],
            '覆盖产业带': ['中国·苏州', '德国·斯图加特', '日本·安城市', '中国·南京'],
        },
        'BMS 与电池包研发': {
            '对应岗位方向': ['电池包', '电池包与充电器', 'GB 31241-2022',
                             '锂电池热失控与 BMS 保护原理', '电池材料', '认证'],
            '可关注组织': ['泉峰', 'TTI 创科实业 Techtronic Industries', '东成集团', '格力博'],
            '覆盖产业带': ['中国·南京', '中国·启东', '中国·常州'],
        },
        '结构与传动设计': {
            '对应岗位方向': ['齿轮箱', '传动轴', '凸轮轴', '结构形式', '传动方式',
                             '运动方式', '齿轮传动原理', '人机与外观'],
            '可关注组织': ['浙江夏厦精密制造股份有限公司', 'Positec 宝时得',
                           '泉峰', '浙江中坚', 'Robert Bosch 博世集团'],
            '覆盖产业带': ['中国·启东', '中国·苏州', '永康基地', '德国·斯图加特'],
        },
        '安规与 EMC 工程': {
            '对应岗位方向': ['GB 3883.1', 'GB 4343.1-2024', '3C 认证', 'CE 认证',
                             '温升', '耐压', '试验项目', '认证'],
            '可关注组织': ['东成集团', 'TTI 创科实业 Techtronic Industries',
                           'Robert Bosch 博世集团', '巨星科技 GreatStar'],
            '覆盖产业带': ['中国·启东', '中国香港', '中国·杭州'],
        },
        '质量与可靠性工程': {
            '对应岗位方向': ['事故案例', '受试机型', '安全', '试验项目',
                             '故障现象', 'GB/T 3883.1-2014'],
            '可关注组织': ['巨星科技 GreatStar', '锐奇股份 KEN', '浙江中坚', '东成集团'],
            '覆盖产业带': ['永康基地', '启东基地', '中国·上海'],
        },
        '压铸/注塑/表面处理工艺': {
            '对应岗位方向': ['高压压铸 HPDC', '塑料注塑成型', '粉末喷涂', '阳极氧化',
                             '制造工艺', '表面处理工艺', '检测工艺'],
            '可关注组织': ['浙江中坚', '宁波大叶', '东成集团'],
            '覆盖产业带': ['永康基地', '启东基地', '中国·宁波'],
        },
        '供应链与采购': {
            '对应岗位方向': ['苏州华之杰电讯股份有限公司', '浙江夏厦精密制造股份有限公司',
                             '零部件供应商', '产业基地', '代工厂'],
            '可关注组织': ['东成集团', '宁波大叶', '浙江德硕科技股份有限公司',
                           'TTI 创科实业 Techtronic Industries'],
            '覆盖产业带': ['启东基地', '永康基地', '中国·东莞'],
        },
        '品牌与渠道营销': {
            '对应岗位方向': ['工业级', '专业级', 'DIY家用级', '销售渠道', '竞品', '品牌'],
            '可关注组织': ['TTI 创科实业 Techtronic Industries',
                           'Stanley Black & Decker 史丹利百得',
                           '巨星科技 GreatStar', 'Positec 宝时得'],
            '覆盖产业带': ['中国·苏州', '中国·杭州', '中国香港'],
        },
        '售后与技术服务': {
            '对应岗位方向': ['维护保养', '维修方案', '使用寿命', '作业环境', '操作步骤',
                             '500V兆欧表', 'GB/T 3787-2017'],
            '可关注组织': ['Robert Bosch 博世集团', '东成集团', 'Makita 牧田'],
            '覆盖产业带': ['中国·启东', '德国·斯图加特', '日本·安城市'],
        },
    }
    for role, groups in TALENT_LINKS.items():
        rid = find_one(role, ('TalentRole',))
        for rel, names in groups.items():
            for nm in names:
                link(rid, rel, nm)

    # 新节点补进层级边
    hier_targets = {e['t'] for e in edges if e['r'] == '层级'}
    for i, pi in parent.items():
        if i not in hier_targets and pi in nodes:
            edges.append(dict(s=pi, r='层级', t=i))

    # ---------------------------------------------------------------- 5. 部门视角入口
    def find(t, name):
        for i, n in nodes.items():
            if n['t'] == t and n['n'] == name:
                return i
        return None
    def find_any(*pairs):
        for t, name in pairs:
            i = find(t, name)
            if i: return i
        return None
    def picks(t, names, limit=None):
        out = []
        for nm in names:
            i = find(t, nm)
            if i and i not in out: out.append(i)
        if limit:
            out = out[:limit]
        return out

    PERSPECTIVES = [
        dict(name='全景总览', icon='◎', role='全产业',
             subtitle='从市场、品牌、产品、技术、供应链到质量与人才，一张图看全电动工具产业',
             questions=['电动工具全产业由哪 13 个大类构成？', '一个品牌如何串起集团、基地、型号、标准与人才？', '从任一节点能沿哪些语义关系继续探索？'],
             route=['产品', '集团品牌', '供应链', '标准', '组织与人才'],
             entries=[('TopCategory', '产品'), ('TopCategory', '集团品牌'), ('TopCategory', '供应链'),
                      ('TopCategory', '标准'), ('TopCategory', '组织与人才'), ('TopCategory', '专利与知识产权')]),
        dict(name='采购寻源', icon='⚙', role='采购',
             subtitle='关键部件 → 公开可核实供应商 → 共用客户 → 产业带，反推寻源与替代半径',
             questions=['智能开关/控制器/小模数齿轮有哪些公开披露供应商？', '华之杰、夏厦精密同时供货哪些整机集团？', '永康与启东两大产业带各聚集哪些整机厂？', '哪些整机厂采用 ODM 代工？'],
             route=['苏州华之杰电讯股份有限公司', '浙江夏厦精密制造股份有限公司', '启东基地', '永康基地'],
             entries=[('Supplier', '苏州华之杰电讯股份有限公司'), ('Supplier', '浙江夏厦精密制造股份有限公司'),
                      ('IndustrialBase', '永康基地'), ('IndustrialBase', '启东基地'),
                      ('OEMFactory', '德硕科技'), ('Part', '齿轮箱')]),
        dict(name='销售选品', icon='▣', role='销售',
             subtitle='需求层级 → 代表制造商 → 品牌型号 → 竞品关系 → 销售渠道',
             questions=['工业级 / 专业级 / DIY家用级的代表厂商分别是谁？', '同品类下哪些品牌型号覆盖重叠、构成直接竞品？', '各品牌通过哪些渠道触达终端？', '锂电工具与园林工具各覆盖哪些品类？'],
             route=['工业级', '专业级', 'DIY家用级', '竞品'],
             entries=[('DemandTier', '工业级'), ('DemandTier', '专业级'), ('DemandTier', 'DIY家用级'),
                      ('SubCategory', '竞品'), ('SubCategory', '销售渠道'), ('Brand', '东成 DongCheng')]),
        dict(name='技术研发', icon='⌘', role='技术',
             subtitle='品类 → 作业功能 → 结构/传动/动力 → 部件 → 材料与技术原理',
             questions=['无刷锂电平台涉及哪些部件、材料与控制功能？', 'Ⅰ/Ⅱ/Ⅲ 类绝缘结构如何决定安规设计？', '冲击钻孔由哪些运动方式与传动件实现？', '工程塑料 / 磁钢 / 电池材料分别用在哪？'],
             route=['功能', '结构', '产品', '材料'],
             entries=[('PartGroup', '外壳与结构'), ('PartGroup', '动力系统'), ('PartGroup', '传动系统'),
                      ('Function', '钻孔'), ('ControlFeature', '无刷控制'), ('Principle', '电磁驱动原理'),
                      ('Principle', '电子换向原理（六步换相/FOC）')]),
        dict(name='专利布局', icon='✦', role='专利',
             subtitle='公开专利线索 → 对应部件/结构 → 保护方向 → 竞品技术路线',
             questions=['CN201164984Y 保护冲击扳手的哪些核心部件？', '减振与弹性联接结构有哪些公开专利线索？', '哪些结构与工艺方向适合做专利布局与规避设计？'],
             route=['CN201164984Y', 'CN115592600B', '结构创新', '传动与冲击机构'],
             entries=[('PatentClue', 'CN201164984Y'), ('PatentClue', 'CN115592600B'),
                      ('PatentDirection', '结构创新'), ('PatentDirection', '传动与冲击机构'),
                      ('PatentDirection', '无刷与智能控制')]),
        dict(name='生产制造', icon='▤', role='生产制造',
             subtitle='制造/装配/表面处理工艺 → 设备工装 → 产业基地 → 代工厂与供应商',
             questions=['铝合金压铸、CNC 后加工、自动绕线分别在哪些工艺节点？', '哪些设备承担外校与检测？', '德硕科技的 ODM 品类与客户是谁？', '启东与永康基地的制造配套有何差异？'],
             route=['制造工艺', '装配工艺', '检测工艺', '产业基地'],
             entries=[('ManufacturingProcess', '高压压铸 HPDC'), ('ManufacturingProcess', '自动绕线'),
                      ('AssemblyProcess', '扭矩控制螺丝拧紧'), ('SubCategory', '检测工艺'),
                      ('IndustrialBase', '启东基地'), ('OEMFactory', '浙江德硕科技股份有限公司')]),
        dict(name='质量合规', icon='✓', role='质量',
             subtitle='标准 → 标准系列 → 试验项目 → 用例/知识点 → 失效案例/失效模式',
             questions=['GB 3883.1 涵盖哪些试验项目与标准条款？', '温升、耐压、EMC 试验的判定规则与设备是什么？', '高频失效模式对应哪些部件与案例？', '3C / CE 认证依据哪些标准与试验？'],
             route=['标准', 'GB 3883 系列', 'GB 3883.1', '温升', '事故案例'],
             entries=[('Standard', 'GB 3883.1'), ('Standard', 'GB 4343.1-2024'),
                      ('Standard', '3C 认证'), ('Standard', 'CE 认证'),
                      ('TestItem', '温升'), ('SubCategory', '事故案例')]),
        dict(name='财务经营', icon='◈', role='财务',
             subtitle='集团营收与份额 → 总部/制造基地 → 品牌组合，做经营对标与资本视角',
             questions=['TTI、博世、史丹利百得、东成 2025 营收与份额如何？', '哪些集团是上市公司、总部与海外制造基地在哪？', '营收规模与旗下品牌/子品牌数量如何对应？'],
             route=['集团母公司', 'TTI 创科实业 Techtronic Industries', 'Robert Bosch 博世集团', '东成集团'],
             entries=[('Company', 'TTI 创科实业 Techtronic Industries'), ('Company', 'Robert Bosch 博世集团'),
                      ('Company', 'Stanley Black & Decker 史丹利百得'), ('Company', '东成集团'),
                      ('Company', '巨星科技 GreatStar'), ('Company', '泉峰')]),
        dict(name='品牌市场', icon='❖', role='品牌',
             subtitle='集团 → 品牌 → 子品牌 → 品类型号 → 需求层级与竞品',
             questions=['一个集团旗下有哪些品牌与子品牌？', '各品牌覆盖哪些品类与需求层级？', '同品类竞品关系如何分布？', '品牌官网与官方商城在哪里？'],
             route=['品牌', '子品牌', '需求层级', '竞品'],
             entries=[('Brand', 'Bosch 博世'), ('Brand', 'DEWALT 得伟'),
                      ('Brand', 'Makita 牧田'), ('Brand', '东成 DongCheng'),
                      ('SubCategory', '子品牌'), ('SubCategory', '竞品')]),
        dict(name='人事人才', icon='♟', role='人事',
             subtitle='从品牌反推人才地图：品牌 → 集团 → 总部/基地 → 技术方向 → 同技术/同基地竞品企业',
             questions=['想找无刷电机/BMS/安规 EMC 人才，该盯哪些品牌与基地？', '某品牌所属集团的总部与制造基地在哪？', '同一产业带或共用供应商链接了哪些整机厂（横向挖人半径）？', '品牌名下有哪些品类与型号，对应哪类研发/工艺岗位？'],
             route=['品牌', 'Robert Bosch 博世集团', '德国·斯图加特', '无刷电机与驱动研发', '安规与 EMC 工程'],
             entries=[('Brand', 'Bosch 博世'), ('Brand', 'Makita 牧田'), ('Brand', 'DEWALT 得伟'),
                      ('Brand', '东成 DongCheng'), ('TalentRole', '无刷电机与驱动研发'),
                      ('TalentRole', '安规与 EMC 工程'), ('TalentNote', '人才探索口径')]),
    ]
    p_nodes = []
    for pi, cfg in enumerate(PERSPECTIVES):
        pid = add_node('Perspective', cfg['name'], '部门视角',
                       cfg['subtitle'] + '｜可探索问题：' + ' '.join(cfg['questions']),
                       {'role': cfg['role'], 'icon': cfg['icon'],
                        'subtitle': cfg['subtitle'], 'questions': cfg['questions'],
                        'route': cfg['route'], 'order': pi})
        nodes[pid]['c'] = '部门视角'
        nodes[pid]['p'].update(hier_level=1, hier_top='部门视角', hier_parent='电动工具')
        p_nodes.append((pid, cfg))
        add_edge(root, '提供视角', pid)
        # 路线节点（真实存在的实体）+ 入口节点
        route_ids = []
        for nm in cfg['route']:
            hit = None
            for i, n in nodes.items():
                if n['n'] == nm and n['t'] != 'Perspective':
                    hit = i; break
            if hit: route_ids.append(hit)
        entry_ids = []
        for t, nm in cfg['entries']:
            hit = find(t, nm)
            if hit and hit not in entry_ids: entry_ids.append(hit)
        for k, eid in enumerate(entry_ids):
            add_edge(pid, '视角入口', eid)
        nodes[pid]['p']['route_ids'] = route_ids
        nodes[pid]['p']['entry_ids'] = entry_ids

    # 重述边清理：同 (s,r,t) 去重，删除自环与悬空边
    valid = set(nodes)
    seen = set(); uniq = []
    for e in edges:
        if e['s'] not in valid or e['t'] not in valid or e['s'] == e['t']:
            continue
        k = (e['s'], e['r'], e['t'])
        if k in seen: continue
        seen.add(k); uniq.append(e)
    edges[:] = uniq

    info['nodes'] = len(nodes)
    info['edges'] = len(edges)
    info['types'] = len(set(n['t'] for n in nodes.values()))
    info['rels'] = len(set(e['r'] for e in edges))
    info['perspectives'] = len(p_nodes)
    info['patents'] = len(patent_ids)
    info['talent_roles'] = len(talent_ids)
    return info
