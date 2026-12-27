package edu.ysu.oslab;

import edu.ysu.oslab.core.AddressUtils;
import edu.ysu.oslab.core.PageSimulator;
import edu.ysu.oslab.core.Policy;
import edu.ysu.oslab.core.SimulationConfig;
import edu.ysu.oslab.core.SimulationSummary;
import edu.ysu.oslab.core.StepRecord;
import edu.ysu.oslab.core.WorkloadGenerator;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;
import java.nio.file.Files;
import java.nio.file.Path;

/**
 * 调试截图中的 240 次随机访问：尝试定位它用的是哪个生成参数，
 * 并逐条核对 FIFO/LRU/CLOCK 是否在语义上真的做出不同决策。
 */
public final class DebugScreenshotCase {
    public static void main(String[] args) throws Exception {
        long seed = args.length > 0 ? Long.parseLong(args[0]) : 20261226L;
        int maxAddress = args.length > 1 ? Integer.decode(args[1]) : 0x7FFF;
        List<Integer> sequence = WorkloadGenerator.generate(240, maxAddress,
                WorkloadGenerator.Mode.UNIFORM, seed);
        Files.writeString(Path.of("os-page-replacement-lab", "教学", "调试-复现序列.txt"),
                sequence.stream().map(a -> AddressUtils.formatAddress(a, 16))
                        .collect(Collectors.joining(", ")) + System.lineSeparator());
        String head = sequence.stream().limit(12).map(a -> AddressUtils.formatAddress(a, 16))
                .reduce((a, b) -> a + ", " + b).orElse("");
        System.out.println("seed=" + seed + ", maxAddress=0x" + Integer.toHexString(maxAddress)
                + ", count=" + sequence.size());
        System.out.println("前 12 个地址：" + head);
        System.out.println("截图里的前几个：44B7H, 4564H, 618DH, 03AAH, 5991H, 1B99H, 0568H, 7298H, ...");
        for (int i = 0; i < 24; i++) {
            System.out.print(AddressUtils.formatAddress(sequence.get(i), 16)
                    + (i == 8 ? "  <-- index 8 (0-based)" : "") + (i == 23 ? "\n" : ", "));
        }
        int targetIndex = -1;
        for (int i = 0; i < sequence.size(); i++) {
            if (sequence.get(i) == 0x44B7) {
                targetIndex = i;
                break;
            }
        }
        System.out.println("0x44B7H 在生成序列中的 0-based 下标=" + targetIndex);

        SimulationConfig config = new SimulationConfig(sequence, 16, 3, true, 100, 10, 2000, 0);
        List<PageSimulator> sims = new ArrayList<>();
        Map<Policy, List<StepRecord>> records = new HashMap<>();
        Map<Policy, List<int[]>> frameStates = new EnumMap<>(Policy.class);
        for (Policy p : Policy.values()) {
            PageSimulator sim = new PageSimulator(config, p);
            List<int[]> states = new ArrayList<>();
            for (int i = 0; i < sequence.size(); i++) {
                sim.access(i);
                states.add(sim.framesSnapshot());
            }
            sims.add(sim);
            records.put(p, sim.records());
            frameStates.put(p, states);
            SimulationSummary s = SimulationSummary.from(p, sim.records());
            System.out.printf("%-6s faults=%3d hits=%2d tlbHits=%2d total=%d%n",
                    p.displayName(), s.faults(), s.hits(), s.tlbHits(), s.totalNs());
        }

        System.out.println("\nFIFO/LRU/CLOCK 第一次状态分歧:");
        int firstDiff = -1;
        for (int i = 0; i < sequence.size(); i++) {
            boolean same = Arrays.equals(frameStates.get(Policy.FIFO).get(i), frameStates.get(Policy.LRU).get(i))
                    && Arrays.equals(frameStates.get(Policy.LRU).get(i), frameStates.get(Policy.CLOCK).get(i));
            if (!same) {
                firstDiff = i;
                break;
            }
        }
        if (firstDiff < 0) {
            System.out.println("  整个 240 步中 FIFO/LRU/CLOCK 的帧状态数组始终完全一致。");
        } else {
            System.out.println("  首次不同在 step=" + (firstDiff + 1));
            for (int i = Math.max(0, firstDiff - 2); i <= firstDiff + 2 && i < sequence.size(); i++) {
                System.out.printf("  step %3d page=%2d %n    FIFO %s : %s%n    LRU  %s : %s%n    CLOCK%s : %s%n",
                        i + 1, AddressUtils.pageOf(sequence.get(i)),
                        Arrays.toString(frameStates.get(Policy.FIFO).get(i)), records.get(Policy.FIFO).get(i).decisionReason(),
                        Arrays.toString(frameStates.get(Policy.LRU).get(i)), records.get(Policy.LRU).get(i).decisionReason(),
                        Arrays.toString(frameStates.get(Policy.CLOCK).get(i)), records.get(Policy.CLOCK).get(i).decisionReason());
            }
        }
        System.out.println("\nFIFO vs LRU 不同帧状态的步数=" + countFrameDiffs(frameStates.get(Policy.FIFO),
                frameStates.get(Policy.LRU)) + " / " + sequence.size());
        System.out.println("FIFO vs CLOCK 不同帧状态的步数=" + countFrameDiffs(frameStates.get(Policy.FIFO),
                frameStates.get(Policy.CLOCK)) + " / " + sequence.size());
        System.out.println("FIFO 与 LRU 的缺页步号集合是否相同=" + faultSteps(records.get(Policy.FIFO))
                .equals(faultSteps(records.get(Policy.LRU))));
        System.out.println("FIFO 与 CLOCK 的缺页步号集合是否相同=" + faultSteps(records.get(Policy.FIFO))
                .equals(faultSteps(records.get(Policy.CLOCK))));
        for (Policy p : List.of(Policy.FIFO, Policy.LRU, Policy.LFU, Policy.OPT, Policy.CLOCK)) {
            System.out.println(p.displayName() + " 命中步号：" + hitSteps(records.get(p)));
        }
        System.out.println("\n重复访问的复用距离分布（两次访问之间出现了多少个不同的页）:");
        Map<Integer, Integer> reuseHistogram = new HashMap<>();
        Map<Integer, Integer> lastSeen = new HashMap<>();
        Set<Integer> seenPages = new HashSet<>();
        for (int i = 0; i < sequence.size(); i++) {
            int page = AddressUtils.pageOf(sequence.get(i));
            if (lastSeen.containsKey(page)) {
                int between = i - lastSeen.get(page) - 1;
                Set<Integer> distinct = new HashSet<>();
                for (int j = lastSeen.get(page) + 1; j < i; j++) {
                    distinct.add(AddressUtils.pageOf(sequence.get(j)));
                }
                reuseHistogram.merge(distinct.size(), 1, Integer::sum);
                if (between < 0) {
                    throw new AssertionError();
                }
            } else {
                seenPages.add(page);
            }
            lastSeen.put(page, i);
        }
        reuseHistogram.entrySet().stream().sorted(Map.Entry.comparingByKey())
                .forEach(e -> System.out.println("  两次访问之间不同页数=" + e.getKey() + " 的重复访问次数=" + e.getValue()));
        int lruTheoreticalHits = reuseHistogram.entrySet().stream()
                .filter(e -> e.getKey() < 3).mapToInt(Map.Entry::getValue).sum();
        System.out.println("唯一页数=" + seenPages.size() + "；LRU 在3帧下可命中的重复访问（复用距离<3）="
                + lruTheoreticalHits);
    }

    private static int countFrameDiffs(List<int[]> a, List<int[]> b) {
        int count = 0;
        for (int i = 0; i < a.size(); i++) {
            if (!Arrays.equals(a.get(i), b.get(i))) {
                count++;
            }
        }
        return count;
    }

    private static List<Integer> faultSteps(List<StepRecord> records) {
        List<Integer> steps = new ArrayList<>();
        for (StepRecord r : records) {
            if (r.pageFault()) {
                steps.add(r.stepIndex() + 1);
            }
        }
        return steps;
    }

    private static List<Integer> hitSteps(List<StepRecord> records) {
        List<Integer> steps = new ArrayList<>();
        for (StepRecord r : records) {
            if (!r.pageFault()) {
                steps.add(r.stepIndex() + 1);
            }
        }
        return steps;
    }
}
