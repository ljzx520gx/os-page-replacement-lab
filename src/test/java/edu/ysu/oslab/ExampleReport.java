package edu.ysu.oslab;

import edu.ysu.oslab.core.AddressUtils;
import edu.ysu.oslab.core.PageSimulator;
import edu.ysu.oslab.core.Policy;
import edu.ysu.oslab.core.SimulationConfig;
import edu.ysu.oslab.core.SimulationSummary;

import java.util.List;

/**
 * 打印指导书两个示例在默认 3 帧、TLB 开启时的结果，供说明书直接引用。
 */
public final class ExampleReport {
    public static void main(String[] args) {
        run("示例 1（16 位）",
                "0E4FH, 144FH, 3820H, 2A4AH, 3E41H, 276AH, 0E10H", 16);
        run("示例 2（20 位扩展模式）",
                "53245H, 5A716H, 78B7H, 5D631H, A1D27H, 136F8H, B4336H, AA5CDH, 7AA33H", 20);
    }

    private static void run(String name, String text, int bits) {
        List<Integer> seq = AddressUtils.parseSequence(text, bits);
        System.out.println("\n" + name);
        System.out.println("页号序列：" + seq.stream().map(a -> Integer.toString(AddressUtils.pageOf(a))).toList());
        SimulationConfig config = new SimulationConfig(seq, bits, 3, true, 100, 10, 2000, 0);
        for (Policy policy : Policy.values()) {
            PageSimulator simulator = new PageSimulator(config, policy);
            for (int i = 0; i < seq.size(); i++) {
                simulator.access(i);
            }
            SimulationSummary s = SimulationSummary.from(policy, simulator.records());
            System.out.printf("%-5s faults=%d tlbHits=%d totalNs=%d%n",
                    policy.displayName(), s.faults(), s.tlbHits(), s.totalNs());
        }
    }
}
