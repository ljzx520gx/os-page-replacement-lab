package edu.ysu.oslab.core;

import java.util.List;
import java.util.Locale;

/**
 * 某算法在某次实验结束后的汇总数据。
 */
public record SimulationSummary(
        Policy policy,
        int steps,
        int frames,
        int faults,
        int hits,
        boolean tlbEnabled,
        int tlbHits,
        int tlbMisses,
        long totalNs
) {
    public static SimulationSummary from(Policy policy, List<StepRecord> records) {
        if (records.isEmpty()) {
            throw new IllegalArgumentException("没有访问记录，无法汇总");
        }
        int faults = 0;
        int hits = 0;
        int tlbHits = 0;
        for (StepRecord r : records) {
            if (r.pageFault()) {
                faults++;
            } else {
                hits++;
            }
            if (r.tlbHit()) {
                tlbHits++;
            }
        }
        StepRecord last = records.get(records.size() - 1);
        boolean tlbEnabled = last.tlbEnabled();
        int tlbMisses = tlbEnabled ? records.size() - tlbHits : 0;
        return new SimulationSummary(policy, records.size(), 0, faults, hits, tlbEnabled,
                tlbHits, tlbMisses, last.cumulativeNs());
    }

    public double faultRate() {
        return steps == 0 ? 0 : (double) faults / steps;
    }

    public double tlbHitRate() {
        return tlbEnabled && steps > 0 ? (double) tlbHits / steps : 0;
    }

    public double averageNs() {
        return steps == 0 ? 0 : (double) totalNs / steps;
    }

    public String formattedAverageNs() {
        return String.format(Locale.ROOT, "%.2f", averageNs());
    }
}
