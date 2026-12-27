package edu.ysu.oslab;

import edu.ysu.oslab.core.PageSimulator;
import edu.ysu.oslab.core.Policy;
import edu.ysu.oslab.core.SimulationConfig;
import edu.ysu.oslab.core.WorkloadGenerator;

import java.util.List;
import java.util.Locale;

/**
 * 教学用：在同一批随机种子下，比较三种负载的平均缺页次数。
 * 说明“为什么均匀随机时 FIFO/LRU/CLOCK 的结果几乎一样”。
 */
public final class WorkloadStudy {
    public static void main(String[] args) {
        int seeds = 100;
        int count = 240;
        int[] ranges = {0x0FFF, 0x1FFF, 0x7FFF}; // 4 / 8 / 32 个逻辑页
        for (int maxAddress : ranges) for (WorkloadGenerator.Mode mode : WorkloadGenerator.Mode.values()) {
            System.out.println("\n" + mode + " | " + seeds + " 个种子 × " + count + " 次访问 | "
                    + ((maxAddress >>> 10) + 1) + " 页 / 3 帧");
            for (Policy policy : Policy.values()) {
                double sumFaults = 0;
                double sumSquares = 0;
                for (long seed = 1; seed <= seeds; seed++) {
                    List<Integer> seq = WorkloadGenerator.generate(count, maxAddress, mode, seed);
                    SimulationConfig config = new SimulationConfig(seq, 16, 3, false, 100, 10, 2000, 0);
                    PageSimulator simulator = new PageSimulator(config, policy);
                    for (int i = 0; i < count; i++) {
                        simulator.access(i);
                    }
                    int f = simulator.faultCount();
                    sumFaults += f;
                    sumSquares += (double) f * f;
                }
                double mean = sumFaults / seeds;
                double sd = Math.sqrt(Math.max(0, sumSquares / seeds - mean * mean));
                System.out.printf(Locale.ROOT, "%-6s 平均缺页 %.1f / %d（%.1f%%），标准差 %.1f%n",
                        policy.displayName(), mean, count, mean * 100.0 / count, sd);
            }
        }
    }
}
