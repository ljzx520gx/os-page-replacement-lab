"""独立于 Java 原型的页面置换复算脚本。

用途：核对截图复现实验的缺页次数、命中步号，确认 Java 的 FIFO/LRU/CLOCK
不是“复制粘贴成同一个算法”，也不是计数写错。

运行（从工作区根目录）：
    python os-page-replacement-lab/教学/调试-独立复算.py
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
text = (HERE / "调试-复现序列.txt").read_text(encoding="utf-8")
addresses = [int(token.strip().rstrip("Hh"), 16) for token in text.replace("\n", " ").split(",") if token.strip()]
pages = [a >> 10 for a in addresses]
F = 3


def fifo(seq):
    frames = [-1] * F
    queue = []
    faults = 0
    hit_steps = []
    for i, page in enumerate(seq, 1):
        if page in frames:
            hit_steps.append(i)
            continue
        faults += 1
        if -1 in frames:
            slot = frames.index(-1)
        else:
            victim = queue.pop(0)
            slot = frames.index(victim)
        frames[slot] = page
        queue.append(page)
    return faults, hit_steps, frames


def lru(seq):
    frames = [-1] * F
    last_used = {}
    faults = 0
    hit_steps = []
    for i, page in enumerate(seq, 1):
        if page in frames:
            hit_steps.append(i)
            last_used[page] = i
            continue
        faults += 1
        if -1 in frames:
            slot = frames.index(-1)
        else:
            victim = min(frames, key=lambda p: (last_used[p], p))
            slot = frames.index(victim)
            del last_used[victim]
        frames[slot] = page
        last_used[page] = i
    return faults, hit_steps, frames


def lfu(seq):
    frames = [-1] * F
    frequency = {}
    last_used = {}
    faults = 0
    hit_steps = []
    for i, page in enumerate(seq, 1):
        if page in frames:
            hit_steps.append(i)
            frequency[page] += 1
            last_used[page] = i
            continue
        faults += 1
        if -1 in frames:
            slot = frames.index(-1)
        else:
            victim = min(frames, key=lambda p: (frequency[p], last_used[p], p))
            slot = frames.index(victim)
            del frequency[victim]
            del last_used[victim]
        frames[slot] = page
        frequency[page] = 1
        last_used[page] = i
    return faults, hit_steps, frames


def opt(seq):
    frames = [-1] * F
    faults = 0
    hit_steps = []
    for i, page in enumerate(seq):
        if page in frames:
            hit_steps.append(i + 1)
            continue
        faults += 1
        if -1 in frames:
            slot = frames.index(-1)
        else:
            def next_use(p):
                for j in range(i + 1, len(seq)):
                    if seq[j] == p:
                        return j
                return 10 ** 9
            victim = max(frames, key=lambda p: (next_use(p), -p))
            slot = frames.index(victim)
        frames[slot] = page
    return faults, hit_steps, frames


def clock(seq):
    frames = [-1] * F
    referenced = [False] * F
    hand = 0
    faults = 0
    hit_steps = []
    for i, page in enumerate(seq, 1):
        if page in frames:
            hit_steps.append(i)
            referenced[frames.index(page)] = True
            continue
        faults += 1
        if -1 in frames:
            slot = frames.index(-1)
        else:
            while referenced[hand]:
                referenced[hand] = False
                hand = (hand + 1) % F
            slot = hand
            hand = (hand + 1) % F
        frames[slot] = page
        referenced[slot] = True
    return faults, hit_steps, frames


print(f"地址数={len(addresses)}, 页数={len(set(pages))}, F={F}")
results = {}
for name, fn in [("FIFO", fifo), ("LRU", lru), ("LFU", lfu), ("OPT", opt), ("CLOCK", clock)]:
    faults, hits, frames = fn(pages)
    results[name] = (faults, hits)
    print(f"{name:5s} faults={faults:3d} hits={len(hits):2d} hit_steps={hits[:10]}...")

assert results["FIFO"][0] == 215
assert results["LRU"][0] == 215
assert results["LFU"][0] == 216
assert results["OPT"][0] == 178
assert results["CLOCK"][0] == 215
assert results["FIFO"][1] == results["LRU"][1] == results["CLOCK"][1]

# 独立的 LRU 理论检验：3 帧下，只有当两次访问之间不同的页数 < 3 时才会命中。
last = {}
reuse_distance_hits = 0
for i, page in enumerate(pages):
    if page in last:
        distinct_between = len(set(pages[last[page] + 1:i]))
        if distinct_between < F:
            reuse_distance_hits += 1
    last[page] = i
print("LRU 的复用距离理论命中数/实际命中数 =", reuse_distance_hits, "/", len(results["LRU"][1]))
assert reuse_distance_hits == len(results["LRU"][1]) == 25
print("独立复算通过：与 Java 统计一致。")
