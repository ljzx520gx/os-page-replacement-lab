package edu.ysu.oslab.core;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * 一个算法的逐步地址变换 + TLB + 页面置换模拟器。
 * 不执行任何 I/O，只做确定性状态推演，便于重复实验与测试。
 */
public final class PageSimulator {
    private final SimulationConfig config;
    private final ReplacementModel replacement;
    private final Set<Integer> tlb = new HashSet<>();
    private final List<StepRecord> records = new ArrayList<>();
    private long cumulativeNs = 0;
    private int tlbHits = 0;
    private int tlbMisses = 0;

    public PageSimulator(SimulationConfig config, Policy policy) {
        this.config = config;
        this.replacement = new ReplacementModel(policy, config.frames());
    }

    public SimulationConfig config() {
        return config;
    }

    public List<StepRecord> records() {
        return Collections.unmodifiableList(records);
    }

    public int[] framesSnapshot() {
        return replacement.framesSnapshot();
    }

    public int faultCount() {
        return replacement.faultCount();
    }

    public int tlbHitCount() {
        return tlbHits;
    }

    public int tlbMissCount() {
        return tlbMisses;
    }

    public long cumulativeNs() {
        return cumulativeNs;
    }

    public StepRecord access(int stepIndex) {
        int address = config.sequence().get(stepIndex);
        int page = AddressUtils.pageOf(address);
        int offset = AddressUtils.offsetOf(address);

        boolean tlbWasHit = config.tlbEnabled() && tlb.contains(page);
        ReplacementModel.ReplacementResult result =
                replacement.access(page, stepIndex, config.sequence());
        boolean fault = result.pageFault();
        if (result.evictedPage() >= 0) {
            // 页被换出后，对应的 TLB 项必须失效，否则会读到错误的物理帧。
            tlb.remove(result.evictedPage());
        }

        long tlbAccess = 0;
        long pageTable = 0;
        long faultTime = 0;
        long restart = 0;
        long data = config.memoryNs();

        if (config.tlbEnabled()) {
            tlbAccess = config.tlbNs();
            if (!tlbWasHit) {
                pageTable = config.memoryNs();
            }
        } else {
            pageTable = config.memoryNs();
        }

        if (fault) {
            faultTime = config.faultNs();
            // 缺页处理已更新 TLB/页表，返回后从产生缺页的指令重新执行。
            restart = config.tlbEnabled() ? config.tlbNs() : config.memoryNs();
        }

        if (config.tlbEnabled()) {
            tlb.add(page);
            if (tlbWasHit) {
                tlbHits++;
            } else {
                tlbMisses++;
            }
        }

        long accessTime = tlbAccess + pageTable + faultTime + restart + data;
        cumulativeNs += accessTime;
        StepRecord record = new StepRecord(
                replacement.policy(), stepIndex, address, page, offset,
                result.frameIndex(), AddressUtils.physicalAddress(result.frameIndex(), offset),
                config.tlbEnabled(), tlbWasHit, fault, result.evictedPage(),
                tlbAccess, pageTable, faultTime, restart, data,
                accessTime, cumulativeNs, result.reason());
        records.add(record);
        return record;
    }

    public LiveView liveView() {
        int[] frames = replacement.framesSnapshot();
        List<Integer> frameList = new ArrayList<>(frames.length);
        for (int frame : frames) {
            frameList.add(frame);
        }
        return new LiveView(replacement.policy(), frameList, replacement.faultCount(),
                replacement.hitCount(), tlbHits, tlbMisses, cumulativeNs);
    }

    public record LiveView(
            Policy policy,
            List<Integer> frames,
            int faults,
            int hits,
            int tlbHits,
            int tlbMisses,
            long cumulativeNs
    ) {
    }
}
