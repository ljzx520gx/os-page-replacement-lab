package edu.ysu.oslab;

import edu.ysu.oslab.core.AddressUtils;
import edu.ysu.oslab.core.PageSimulator;
import edu.ysu.oslab.core.Policy;
import edu.ysu.oslab.core.ReplacementModel;
import edu.ysu.oslab.core.SimulationConfig;
import edu.ysu.oslab.core.SimulationSummary;
import edu.ysu.oslab.core.StepRecord;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/**
 * 无第三方依赖的核心自检程序。运行方式见 README。
 */
public final class CoreSelfTest {
    private static int passed = 0;

    public static void main(String[] args) {
        List<Integer> sequence = AddressUtils.parseSequence(
                "0E8AH、0AF4H、0577H、0DBAH、12C5H、07EAH、0C58H、1496H", 16);
        assertEquals(8, sequence.size(), "默认序列条数");
        assertEquals(List.of(3, 2, 1, 3, 4, 1, 3, 5),
                sequence.stream().map(AddressUtils::pageOf).toList(), "默认序列页号");
        assertEquals(0xE8A & 0x3FF, AddressUtils.offsetOf(0xE8A), "页内偏移");

        SimulationConfig fifoConfig = config(sequence, 3, true, 0);
        for (Policy policy : Policy.values()) {
            PageSimulator simulator = new PageSimulator(fifoConfig, policy);
            for (int i = 0; i < sequence.size(); i++) {
                simulator.access(i);
            }
            checkTiming(simulator.records(), fifoConfig);
        }

        SimulationSummary fifo = simulate(Policy.FIFO, fifoConfig);
        SimulationSummary lru = simulate(Policy.LRU, fifoConfig);
        SimulationSummary lfu = simulate(Policy.LFU, fifoConfig);
        SimulationSummary opt = simulate(Policy.OPT, fifoConfig);
        SimulationSummary clock = simulate(Policy.CLOCK, fifoConfig);

        assertEquals(6, fifo.faults(), "FIFO 缺页次数");
        assertEquals(2, fifo.tlbHits(), "FIFO TLB 命中次数");
        assertEquals(13540L, fifo.totalNs(), "FIFO 总时间");
        assertEquals(5, lru.faults(), "LRU 缺页次数");
        assertEquals(11430L, lru.totalNs(), "LRU 总时间");
        assertEquals(5, lfu.faults(), "LFU 缺页次数");
        assertEquals(11430L, lfu.totalNs(), "LFU 总时间");
        assertEquals(5, opt.faults(), "OPT 缺页次数");
        assertEquals(11430L, opt.totalNs(), "OPT 总时间");
        assertEquals(6, clock.faults(), "CLOCK 缺页次数");
        assertEquals(13540L, clock.totalNs(), "CLOCK 总时间");

        SimulationConfig noTlbConfig = config(sequence, 3, false, 0);
        SimulationSummary noTlbLru = simulate(Policy.LRU, noTlbConfig);
        assertEquals(5, noTlbLru.faults(), "无 TLB：LRU 缺页次数不变");
        assertEquals(0, noTlbLru.tlbHits(), "无 TLB：没有 TLB 命中");
        assertEquals(12100L, noTlbLru.totalNs(), "无 TLB：LRU 总时间");
        checkTiming(new PageSimulator(noTlbConfig, Policy.LRU).records(), noTlbConfig);

        // 检查 LRU 在访问命中时确实更新次序：访问 1,2,3,1,4 时淘汰 2 而不是 1。
        List<Integer> pages = List.of(1, 2, 3, 1, 4);
        ReplacementModel lruModel = new ReplacementModel(Policy.LRU, 3);
        for (int i = 0; i < pages.size(); i++) {
            lruModel.access(pages.get(i), i, pages.stream().map(p -> p * 1024).toList());
        }
        assertEquals(List.of(1, 3, 4), lruModel.residentPages().stream().sorted().toList(),
                "LRU 命中会刷新最近使用次序");

        // 示例 2 是 5 位十六进制地址；默认 16 位模式必须给出明确错误，切换 20 位扩展模式后可解析。
        boolean rejected = false;
        try {
            AddressUtils.parseSequence("53245H", 16);
        } catch (IllegalArgumentException ex) {
            rejected = ex.getMessage().contains("20 位");
        }
        assertTrue(rejected, "16 位模式应拒绝示例 2 的 20 位地址并提示切换模式");
        List<Integer> wide = AddressUtils.parseSequence(
                "53245H，5A716H，78B7H，5D631H，A1D27H，136F8H，B4336H，AA5CDH，7AA33H", 20);
        assertEquals(9, wide.size(), "20 位示例条数");
        assertEquals(0x14C, AddressUtils.pageOf(0x53245), "20 位示例第一个页号");
        assertEquals(0x245, AddressUtils.offsetOf(0x53245), "20 位示例第一个偏移");

        // FIFO 的 Belady 异常：同样的访问序列，4 帧反而比 3 帧缺页更多。
        List<Integer> beladyPages = List.of(1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5);
        List<Integer> beladySequence = beladyPages.stream().map(p -> p * 1024 + 0x28).toList();
        SimulationSummary fifo3 = simulate(Policy.FIFO, config(beladySequence, 3, false, 0));
        SimulationSummary fifo4 = simulate(Policy.FIFO, config(beladySequence, 4, false, 0));
        assertTrue(fifo4.faults() > fifo3.faults(), "FIFO 在 1,2,3,4,1,2,5,1,2,3,4,5 上出现 Belady 异常");
        System.out.println("Belady 示例（FIFO，TLB 关）：frames=3 faults=" + fifo3.faults()
                + "；frames=4 faults=" + fifo4.faults());

        System.out.println("CoreSelfTest passed: " + passed + " checks");
        System.out.println("默认序列 (frames=3, TLB=on):");
        System.out.println("FIFO  faults=" + fifo.faults() + " tlbHits=" + fifo.tlbHits() + " totalNs=" + fifo.totalNs());
        System.out.println("LRU   faults=" + lru.faults() + " tlbHits=" + lru.tlbHits() + " totalNs=" + lru.totalNs());
        System.out.println("LFU   faults=" + lfu.faults() + " tlbHits=" + lfu.tlbHits() + " totalNs=" + lfu.totalNs());
        System.out.println("OPT   faults=" + opt.faults() + " tlbHits=" + opt.tlbHits() + " totalNs=" + opt.totalNs());
        System.out.println("CLOCK faults=" + clock.faults() + " tlbHits=" + clock.tlbHits() + " totalNs=" + clock.totalNs());
    }

    private static SimulationConfig config(List<Integer> sequence, int frames, boolean tlb, int delay) {
        return new SimulationConfig(sequence, 16, frames, tlb, 100, 10, 2000, delay);
    }

    private static SimulationSummary simulate(Policy policy, SimulationConfig config) {
        PageSimulator simulator = new PageSimulator(config, policy);
        for (int i = 0; i < config.sequence().size(); i++) {
            simulator.access(i);
        }
        return SimulationSummary.from(policy, simulator.records());
    }

    private static void checkTiming(List<StepRecord> records, SimulationConfig config) {
        long cumulative = 0;
        for (StepRecord r : records) {
            long sum = r.tlbAccessNs() + r.pageTableAccessNs() + r.faultHandlingNs()
                    + r.restartAccessNs() + r.dataAccessNs();
            assertEquals(sum, r.accessTimeNs(), "时间拆分之和等于本次耗时");
            cumulative += r.accessTimeNs();
            assertEquals(cumulative, r.cumulativeNs(), "累计时间");
            assertEquals(config.memoryNs(), r.dataAccessNs(), "每次访问都有数据访问时间");
            if (r.pageFault()) {
                assertEquals(config.faultNs(), r.faultHandlingNs(), "缺页处理时间");
                assertEquals(config.tlbEnabled() ? config.tlbNs() : config.memoryNs(),
                        r.restartAccessNs(), "缺页处理后重新执行");
            } else {
                assertEquals(0L, r.faultHandlingNs(), "非缺页没有处理时间");
                assertEquals(0L, r.restartAccessNs(), "非缺页没有重新执行");
            }
            if (r.tlbEnabled() && r.tlbHit()) {
                assertEquals(config.tlbNs() + config.memoryNs(), r.accessTimeNs(), "TLB 命中耗时");
            }
        }
    }

    private static void assertTrue(boolean condition, String what) {
        if (!condition) {
            throw new AssertionError(what);
        }
        passed++;
    }

    private static void assertEquals(Object expected, Object actual, String what) {
        if (!java.util.Objects.equals(expected, actual)) {
            throw new AssertionError(what + "：expected=" + expected + ", actual=" + actual);
        }
        passed++;
    }
}
