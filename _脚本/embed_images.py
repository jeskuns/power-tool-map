# -*- coding: utf-8 -*-
"""把缩略图 base64 内嵌成分片 JSON，减少 Pages 部署文件数。

产出：
  data/images/index.json   { "路径": [分片号, dataURI长度] }  轻量索引
  data/images/shard_NN.json { "路径": "data:image/...;base64,..." }  每片 <= 18MB
前端按需 fetch 分片，避免首屏下载上百 MB。
"""
import os, json, base64, mimetypes

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GRAPH = os.path.join(ROOT, 'data', 'graph.json')
OUT = os.path.join(ROOT, 'data', 'images')
MAX_SHARD = 18 * 1024 * 1024  # 18MB，安全低于 Pages 25MiB
# 集团 logo 物理文件只在知识库源目录中，仓库内不保留物理副本
GROUP_SRC = os.path.join(os.path.dirname(os.path.dirname(ROOT)), '数字化', '电动工具知识库',
                         '电动工具竞品型号库', '图片数据', 'groups')

os.makedirs(OUT, exist_ok=True)

# 增量：只补图谱新增且索引中尚不存在的图片；已有分片（00..06）保持不动
index_path = os.path.join(OUT, 'index.json')
index = json.load(open(index_path, encoding='utf-8')) if os.path.exists(index_path) else {}
d = json.load(open(GRAPH, encoding='utf-8'))
paths = sorted({n['img'] for n in d['nodes'] if n.get('img')} - set(index))
print('图谱引用图片路径:', len({n['img'] for n in d['nodes'] if n.get('img')}),
      '新增待嵌入:', len(paths))
if not paths:
    print('无新增图片，索引与分片保持不变')
    raise SystemExit(0)

def mime(path):
    ext = os.path.splitext(path)[1].lower()
    return {'.webp':'image/webp', '.png':'image/png', '.jpg':'image/jpeg',
            '.jpeg':'image/jpeg', '.gif':'image/gif', '.svg':'image/svg+xml'}.get(ext, 'application/octet-stream')

new_index = {}
shard_no = 1 + max((v[0] for v in index.values()), default=-1)
shard = {}
shard_bytes = 0
shards_written = 0

def flush():
    global shard, shard_bytes, shard_no, shards_written
    if not shard:
        return
    fn = 'shard_%02d.json' % shard_no
    with open(os.path.join(OUT, fn), 'w', encoding='utf-8') as f:
        json.dump(shard, f, ensure_ascii=False, separators=(',', ':'))
    size = os.path.getsize(os.path.join(OUT, fn))
    print('  写出 %s: %d 张, %.1f MB' % (fn, len(shard), size/1048576))
    shard = {}
    shard_bytes = 0
    shard_no += 1
    shards_written += 1

missing = []
for p in paths:
    full = os.path.join(ROOT, p)
    if p.startswith('assets/thumbs/groups/'):
        full = os.path.join(GROUP_SRC, os.path.basename(p))
    if not os.path.exists(full):
        missing.append(p)
        continue
    with open(full, 'rb') as f:
        raw = f.read()
    uri = 'data:%s;base64,%s' % (mime(p), base64.b64encode(raw).decode('ascii'))
    est = len(uri.encode('utf-8'))
    if shard and shard_bytes + est > MAX_SHARD:
        flush()
    shard[p] = uri
    new_index[p] = [shard_no, est]
    shard_bytes += est

flush()

index.update(new_index)
with open(index_path, 'w', encoding='utf-8') as f:
    json.dump(index, f, ensure_ascii=False, separators=(',', ':'))

idx_size = os.path.getsize(index_path)
print('完成: 新增 %d 片, 索引 %.2f MB, 缺失 %d' % (shards_written, idx_size/1048576, len(missing)))
if missing:
    print('缺失样例:', missing[:10])
