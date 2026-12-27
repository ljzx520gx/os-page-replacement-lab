package edu.ysu.oslab.core;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * 一个页面置换算法实例（每个算法实例只属于一个工作线程）。
 */
public final class ReplacementModel {
    private final Policy policy;//方法enum
    private final int capacity; //最大页数
    private final int[] frames;
    private final Map<Integer, Integer> pageToFrame = new HashMap<>();
    private final ArrayDeque<Integer> fifoQueue = new ArrayDeque<>();
    private final Map<Integer, Long> lastUsed = new HashMap<>();
    private final Map<Integer, Integer> frequency = new HashMap<>();
    private final boolean[] clockReference;
    private int clockHand = 0;
    private int faults = 0;
    private int references = 0;

    public ReplacementModel(Policy policy, int capacity) {
        this.policy = policy;
        this.capacity = capacity;
        this.frames = new int[capacity];
        this.clockReference = new boolean[capacity];
        Arrays.fill(frames, -1);
    }

    public Policy policy() {
        return policy;
    }

    public int capacity() {
        return capacity;
    }

    public int faultCount() {
        return faults;
    }

    public int hitCount() {
        return references - faults;
    }

    public int[] framesSnapshot() {
        return frames.clone();
    }

    public List<Integer> residentPages() {
        return new ArrayList<>(pageToFrame.keySet());
    }

    /**
     * 处理一次页号访问。页号命中只更新算法元数据；缺页时按策略选出帧和受害者（若有）。
     */
    public ReplacementResult access(int page, int stepIndex, List<Integer> fullSequence) {
        references++;
        Integer hitFrame = pageToFrame.get(page);
        if (hitFrame != null) {
            onHit(page, hitFrame, stepIndex);
            return new ReplacementResult(hitFrame, -1, false,
                    "页 P" + page + " 已在帧 F" + hitFrame + "，无需置换");
        }

        faults++;
        int slot;
        int victim = -1;
        String reason;
        if (pageToFrame.size() < capacity) {
            slot = firstFreeFrame();
            reason = "缺页装入空闲帧 F" + slot;
        } else {
            victim = chooseVictim(page, stepIndex, fullSequence);
            reason = victimReason(victim, stepIndex, fullSequence);
            slot = pageToFrame.remove(victim);
            lastUsed.remove(victim);
            frequency.remove(victim);
            if (policy == Policy.CLOCK) {
                // clockReference 在重新装入时重置
                clockReference[slot] = false;
            }
            frames[slot] = -1;
        }

        frames[slot] = page;
        pageToFrame.put(page, slot);
        lastUsed.put(page, (long) stepIndex);
        frequency.put(page, 1);
        if (policy == Policy.FIFO) {
            fifoQueue.addLast(page);
        }
        if (policy == Policy.CLOCK) {
            clockReference[slot] = true;
        }
        return new ReplacementResult(slot, victim, true,
                "缺页：装入帧 F" + slot + (victim >= 0 ? "；" + reason : "；" + reason));
    }

    private void onHit(int page, int frame, int stepIndex) {
        lastUsed.put(page, (long) stepIndex);
        frequency.merge(page, 1, Integer::sum);
        if (policy == Policy.CLOCK) {
            clockReference[frame] = true;
        }
    }

    private int firstFreeFrame() {
        for (int i = 0; i < frames.length; i++) {
            if (frames[i] == -1) {
                return i;
            }
        }
        throw new IllegalStateException("没有空闲帧且驻留页数未满，状态不一致");
    }

    private int chooseVictim(int incomingPage, int stepIndex, List<Integer> sequence) {
        return switch (policy) {
            case FIFO -> fifoQueue.pollFirst();
            case LRU -> Collections.min(pageToFrame.keySet(), (a, b) -> {
                int c = Long.compare(lastUsed.get(a), lastUsed.get(b));
                return c != 0 ? c : Integer.compare(a, b);
            });
            case LFU -> Collections.min(pageToFrame.keySet(), (a, b) -> {
                int c = Integer.compare(frequency.get(a), frequency.get(b));
                if (c != 0) {
                    return c;
                }
                c = Long.compare(lastUsed.get(a), lastUsed.get(b));
                return c != 0 ? c : Integer.compare(a, b);
            });
            case OPT -> chooseOpt(stepIndex, sequence);
            case CLOCK -> chooseClock();
        };
    }

    private int chooseOpt(int stepIndex, List<Integer> sequence) {
        int victim = -1;
        int farthestNextUse = -1;
        for (int resident : pageToFrame.keySet()) {
            int next = -1;
            for (int i = stepIndex + 1; i < sequence.size(); i++) {
                if (AddressUtils.pageOf(sequence.get(i)) == resident) {
                    next = i;
                    break;
                }
            }
            int effectiveNext = next == -1 ? Integer.MAX_VALUE : next;
            if (effectiveNext > farthestNextUse
                    || (effectiveNext == farthestNextUse && (victim == -1 || resident < victim))) {
                farthestNextUse = effectiveNext;
                victim = resident;
            }
        }
        return victim;
    }

    private int chooseClock() {
        while (true) {
            int candidate = frames[clockHand];
            if (clockReference[clockHand]) {
                clockReference[clockHand] = false;
                clockHand = (clockHand + 1) % capacity;
            } else {
                int victim = candidate;
                clockHand = (clockHand + 1) % capacity;
                return victim;
            }
        }
    }

    private String victimReason(int victim, int stepIndex, List<Integer> sequence) {
        return switch (policy) {
            case FIFO -> "FIFO 淘汰最早装入的页 P" + victim;
            case LRU -> {
                long step = lastUsed.get(victim);
                yield "LRU 淘汰最久未使用的页 P" + victim + "（上次访问：第 " + (step + 1) + " 次）";
            }
            case LFU -> "LFU 淘汰访问次数最少的页 P" + victim
                    + "（驻留期间 " + frequency.get(victim) + " 次）";
            case OPT -> {
                int next = -1;
                for (int i = stepIndex + 1; i < sequence.size(); i++) {
                    if (AddressUtils.pageOf(sequence.get(i)) == victim) {
                        next = i;
                        break;
                    }
                }
                yield next == -1
                        ? "OPT 淘汰以后不再使用的页 P" + victim
                        : "OPT 淘汰未来最晚才会使用的页 P" + victim + "（下一次在第 " + (next + 1) + " 次）";
            }
            case CLOCK -> "CLOCK 扫描后淘汰访问位为 0 的页 P" + victim;
        };
    }

    public record ReplacementResult(int frameIndex, int evictedPage, boolean pageFault, String reason) {
    }
}
