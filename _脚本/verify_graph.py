# -*- coding: utf-8 -*-
"""图谱质量门禁：把「单父层级、13 大类互通、零孤立、视角可达、资源一致」固化成可重复校验。

用法：python _脚本/verify_graph.py
退出码 0 = 全部通过；1 = 存在退化项。
"""
import json, os, re, sys, collections

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
g = json.load(open(os.path.join(OUT, 'data', 'graph.json'), encoding='utf-8'))
idx = json.load(open(os.path.join(OUT, 'data', 'images', 'index.json'), encoding='utf-8'))
html = open(os.path.join(OUT, 'index.html'), encoding='utf-8').read()
app = open(os.path.join(OUT, 'assets', 'app.js'), encoding='utf-8').read()

nodes = {n['id']: n for n in g['nodes']}
edges = g['edges']
fails, warns = [], []

def check(ok, msg):
    (print('  OK  ' + msg) if ok else (fails.append(msg), print('  FAIL ' + msg)))

print('== 1. 元数据与基本完整性 ==')
check(g['meta']['nodes'] == len(nodes), f"meta.nodes={g['meta']['nodes']} 与实体 {len(nodes)} 一致")
check(g['meta']['edges'] == len(edges), f"meta.edges={g['meta']['edges']} 与关系 {len(edges)} 一致")
keys = [(e['s'], e['r'], e['t']) for e in edges]
check(len(keys) == len(set(keys)), '无重复三元组')
check(all(e['s'] in nodes and e['t'] in nodes and e['s'] != e['t'] for e in edges), '无悬空边/自环')
deg = collections.Counter()
for e in edges:
    deg[e['s']] += 1; deg[e['t']] += 1
check(sum(1 for i in nodes if deg[i] == 0) == 0, '全图零孤立')

print('== 2. 单父规范层级树（防重述/防平铺退化） ==')
hier = [e for e in edges if e['r'] == '层级']
par = collections.defaultdict(list)
for e in hier: par[e['t']].append(e['s'])
roots = [n['id'] for n in g['nodes'] if n['t'] == 'Root']
check(len(roots) == 1, '唯一根节点')
check(all(len(par[i]) == 1 for i in nodes if i not in roots and nodes[i]['t'] != 'Perspective'),
      f'非根/非视角节点 100% 恰有 1 个层级父节点（{len(hier)} 条层级边）')
check(not any(len(v) > 1 for v in par.values()), '零多父归类')
# 层级单调无环
lv = {}
def dfs(i, stack):
    if i in lv: return lv[i]
    if i in stack: return 99
    stack.add(i)
    v = 0 if i not in par else dfs(par[i][0], stack) + 1
    stack.remove(i); lv[i] = v; return v
for i in nodes: dfs(i, set())
check(max(lv.values()) < 99, '层级树无环')
check(all(nodes[i]['p'].get('hier_level') == lv[i] for i in nodes if nodes[i]['t'] != 'Perspective'),
      'p.hier_level 与实际层级深度一致')
old = [e['r'] for e in edges if e['r'] in ('归属大类', '涵盖大类', '细分', '归类')]
check(not old, f'无重述旧层级边（{len(old)} 条）')

print('== 3. 13 大类骨架与跨类互通 ==')
tops = {n['n']: n['id'] for n in g['nodes'] if n['t'] == 'TopCategory'}
check(len(tops) == 13, f'顶层大类 13 个：{"/".join(tops)}')
for need in ('专利与知识产权', '组织与人才'):
    check(need in tops, f'新增大类「{need}」存在')

def top_of(i):
    cur, seen = i, set()
    while cur in par and cur not in seen:
        seen.add(cur); cur = par[cur][0]
        if nodes[cur]['t'] == 'TopCategory': return nodes[cur]['n']
    return ''
tm = {i: top_of(i) for i in nodes}
cross = collections.Counter()
for e in edges:
    a, b = tm.get(e['s'], ''), tm.get(e['t'], '')
    if a and b and a != b: cross[tuple(sorted((a, b)))] += 1
for name in tops:
    c = sum(v for k, v in cross.items() if name in k)
    if name in ('专利与知识产权', '组织与人才'):
        check(c >= 30, f'「{name}」跨大类边 {c} 条（≥30，非孤岛）')
    else:
        check(c >= 10, f'「{name}」跨大类边 {c} 条（≥10）')
print('  跨类边总数:', sum(cross.values()))

print('== 4. 部门视角与探索路线 ==')
pers = [n for n in g['nodes'] if n['t'] == 'Perspective']
check(len(pers) == 10, f'部门视角 10 个：{"/".join(n["n"] for n in pers)}')
for p in pers:
    eids = p['p'].get('entry_ids', [])
    rids = p['p'].get('route_ids', [])
    check(len(eids) >= 4 and len(rids) >= 3 and all(i in nodes for i in eids + rids),
          f'「{p["n"]}」入口 {len(eids)} / 路线 {len(rids)} 全部命中真实节点')
check(all(any(e['s'] == roots[0] and e['r'] == '提供视角' and e['t'] == p['id'] for e in edges) for p in pers),
      '根节点连到全部部门视角')

print('== 5. 图片分片与前端缓存版本 ==')
imgs = [n['img'] for n in g['nodes'] if n.get('img')]
check(all(p in idx for p in imgs), f'{len(imgs)} 条 img 路径 100% 命中 images/index.json')
vers = set(re.findall(r'\?v=(2026\d+[a-z])', html + app))
check(len(vers) == 1, f'index.html 与 app.js 缓存版本统一：{vers}')
check('assets/layouts.js' in html, '11 种显示形式脚本已挂载')

print('\n结果:', 'PASS' if not fails else f'FAIL ({len(fails)} 项)', '| 警告:', len(warns))
sys.exit(1 if fails else 0)
