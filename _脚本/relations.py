# -*- coding: utf-8 -*-
"""知识图谱关系补全：根节点连顶层概念、知识点之间建立语义关联。

增量幂等：只补缺失的边，不删除已有边、不改节点（因此图片分片索引不受影响）。
被 build_graph.py 在输出前调用；也可单独对现有 graph.json 就地补边：
    python relations.py <graph.json>
"""
import re, sys, json
from collections import defaultdict, Counter

STOP = set('的 了 和 与 在 是 有 及 等 为 对 中 上 下 不 可 以 通过 进行 使用 以及 一个 一种 相关'.split())
STD_RE = re.compile(r'(?:GB/?T?\s?|IEC|EN|ISO|CISPR|UL)\s*[\d\.]+(?:-\d+)?')
WORD_RE = re.compile(r'[\u4e00-\u9fff]{2,4}')

# 根节点 -> 顶层概念：关系名
ROOT_LINKS = {
    'PartGroup':'包含系统', 'Function':'涵盖功能', 'Principle':'依据原理',
    'SafetyClass':'防护等级', 'PowerSource':'动力来源', 'UseDomain':'适用领域',
    'KPDomain':'包含知识点领域', 'Category':'涵盖品类', 'Brand':'拥有品牌',
    'Material':'包含材料', 'FailureMode':'典型失效模式',
}
MAX_KP_DEG = 6      # 每个知识点最多补几条知识点间边
MAX_GROUP = 24      # 同标准/同关键词的分组超过此规模就跳过，防止爆炸


def augment_relations(nodes, edges):
    """nodes: {id: node} 或 [node]; edges: [{s,r,t}]。返回新增边数（原地修改 edges）。"""
    byid = nodes if isinstance(nodes, dict) else {n['id']: n for n in nodes}
    exist = set((e['s'], e['r'], e['t']) for e in edges)
    added = []

    def add(s, r, t):
        if s == t or s not in byid or t not in byid:
            return False
        k = (s, r, t)
        if k in exist:
            return False
        exist.add(k)
        added.append({'s': s, 'r': r, 't': t})
        return True

    # 1) 根节点连到所有顶层概念
    root = next((nid for nid, n in byid.items() if n.get('t') == 'Root'), None)
    if root:
        for nid, n in byid.items():
            rel = ROOT_LINKS.get(n.get('t'))
            if rel:
                add(root, rel, nid)

    # 2) 知识点之间
    kps = [n for n in byid.values() if n.get('t') == 'KnowledgePoint']
    # 度数从已有补边初始化，保证脚本可重复运行（幂等）：复跑不会因上限重置又追加边
    deg = defaultdict(int)
    for e in edges:
        if e['r'] in ('共同依据标准', '相关知识点'):
            deg[e['s']] += 1
            deg[e['t']] += 1

    # 2a) 依据同一标准
    by_std = defaultdict(list)
    for n in kps:
        basis = (n.get('p') or {}).get('basis', '') or ''
        for m in STD_RE.findall(basis):
            by_std[re.sub(r'\s+', '', m)].append(n['id'])
    for sid, ids in by_std.items():
        ids = list(dict.fromkeys(ids))
        if len(ids) > MAX_GROUP:
            continue
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                a, b = ids[i], ids[j]
                if deg[a] >= MAX_KP_DEG or deg[b] >= MAX_KP_DEG:
                    continue
                if add(a, '共同依据标准', b):
                    deg[a] += 1
                    deg[b] += 1

    # 2b) 同领域标题关键词共现
    by_dom = defaultdict(list)
    for n in kps:
        by_dom[n.get('c', '')].append(n)
    for dom, ns in by_dom.items():
        w2i = defaultdict(list)
        for n in ns:
            for w in set(WORD_RE.findall(n.get('n', ''))):
                if w not in STOP:
                    w2i[w].append(n['id'])
        for w, ids in w2i.items():
            ids = list(dict.fromkeys(ids))
            if len(ids) > MAX_GROUP:
                continue
            for i in range(len(ids)):
                for j in range(i + 1, len(ids)):
                    a, b = ids[i], ids[j]
                    if deg[a] >= MAX_KP_DEG or deg[b] >= MAX_KP_DEG:
                        continue
                    if add(a, '相关知识点', b):
                        deg[a] += 1
                        deg[b] += 1

    edges.extend(added)
    return len(added)


if __name__ == '__main__':
    path = sys.argv[1]
    g = json.load(open(path, encoding='utf-8'))
    nodes = {n['id']: n for n in g['nodes']}
    added = augment_relations(nodes, g['edges'])
    g['nodes'] = list(nodes.values())
    g['meta']['edges'] = len(g['edges'])
    g['meta']['rels'] = dict(Counter(e['r'] for e in g['edges']))
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(g, f, ensure_ascii=False, separators=(',', ':'))
    print('新增边:', added, '现有边:', len(g['edges']))
