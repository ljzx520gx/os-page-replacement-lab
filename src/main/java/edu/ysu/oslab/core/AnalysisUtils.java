package edu.ysu.oslab.core;

import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import java.util.Optional;
import java.util.stream.Collectors;

/**
 * 把一次实验的汇总结果转成可读的结论文字，帮助报告直接引用。
 */
public final class AnalysisUtils {
    private AnalysisUtils() {
    }

    public static String buildInsights(List<SimulationSummary> summaries, SimulationConfig config) {
        if (summaries == null || summaries.isEmpty()) {
            return "运行一次实验后，这里会给出自动对比结论。";
        }
        StringBuilder sb = new StringBuilder();
        sb.append("【本次配置】").append(config.sequence().size()).append(" 次访问，")
                .append(config.frames()).append(" 个驻留帧，")
                .append(config.addressBits()).append(" 位地址，TLB：")
                .append(config.tlbEnabled() ? "开启" : "关闭").append('\n');
        sb.append("内存访问 ").append(config.memoryNs()).append(" ns，TLB ")
                .append(config.tlbNs()).append(" ns，缺页处理 ").append(config.faultNs()).append(" ns。\n\n");

        sb.append("【一次访问的时间口径】\n");
        if (config.tlbEnabled()) {
            sb.append("TLB 命中 = 访问 TLB + 访问数据 = ")
                    .append(config.tlbNs() + config.memoryNs()).append(" ns；\n");
            sb.append("TLB 未命中但页在内存 = 访问 TLB + 访问页表 + 访问数据 = ")
                    .append(config.tlbNs() + 2 * config.memoryNs()).append(" ns；\n");
            sb.append("缺页 = TLB + 页表 + 缺页处理 + 重执行 TLB + 数据 = ")
                    .append(2 * config.tlbNs() + 2 * config.memoryNs() + config.faultNs()).append(" ns。\n\n");
        } else {
            sb.append("TLB 关闭：页在内存 = 访问页表 + 访问数据 = ")
                    .append(2 * config.memoryNs()).append(" ns；\n");
            sb.append("缺页 = 首次页表 + 缺页处理 + 重新执行页表 + 数据 = ")
                    .append(3 * config.memoryNs() + config.faultNs()).append(" ns。\n\n");
        }

        sb.append("【本次结果】\n");
        List<SimulationSummary> byFaults = summaries.stream()
                .sorted(Comparator.comparingInt(SimulationSummary::faults)
                        .thenComparingLong(SimulationSummary::totalNs)
                        .thenComparing(s -> s.policy().displayName()))
                .toList();
        for (SimulationSummary s : byFaults) {
            sb.append(String.format(Locale.ROOT,
                    "%-6s 缺页 %2d 次（%.1f%%），TLB 命中率 %.1f%%，总耗时 %d ns，平均 %.2f ns/次。%n",
                    s.policy().displayName(), s.faults(), s.faultRate() * 100,
                    s.tlbHitRate() * 100, s.totalNs(), s.averageNs()));
        }
        SimulationSummary bestFaults = byFaults.get(0);
        SimulationSummary bestTime = summaries.stream()
                .min(Comparator.comparingLong(SimulationSummary::totalNs)
                        .thenComparing(s -> s.policy().displayName()))
                .orElseThrow();
        sb.append("\n缺页最少：").append(bestFaults.policy().displayName())
                .append("（").append(bestFaults.faults()).append(" 次）；总耗时最低：")
                .append(bestTime.policy().displayName()).append("（")
                .append(bestTime.totalNs()).append(" ns）。\n");

        Optional<SimulationSummary> opt = summaries.stream()
                .filter(s -> s.policy() == Policy.OPT).findFirst();
        if (opt.isPresent()) {
            SimulationSummary oracle = opt.get();
            String gaps = summaries.stream()
                    .filter(s -> s.policy() != Policy.OPT)
                    .filter(s -> s.faults() > oracle.faults())
                    .map(s -> s.policy().displayName() + " 多 " + (s.faults() - oracle.faults()) + " 次")
                    .collect(Collectors.joining("，"));
            if (gaps.isEmpty()) {
                sb.append("其他算法与 OPT 的缺页次数相同，没有额外缺页空间。\n");
            } else {
                sb.append("相对 OPT 参照：").append(gaps)
                        .append("。OPT 需要预知未来，只作为缺页数的离线参照；不能据此说不满足 OPT 的算法实现错误。\n");
            }
        }

        sb.append("\n【怎么解释给老师听】\n");
        if (config.tlbEnabled()) {
            sb.append("TLB 命中比“TLB 未命中但页在内存”少一次页表访问（省 ")
                    .append(config.memoryNs()).append(" ns）；缺页比 TLB 命中多出页表访问、缺页处理和一次重执行（多 ")
                    .append(config.memoryNs() + config.faultNs()).append(" ns）。\n");
        } else {
            sb.append("关闭 TLB 后每次地址变换都要访问页表，观察总耗时与 TLB 开启时的差异即可得到 TLB 的收益。\n");
        }
        sb.append("LRU/LFU 利用历史访问信息预测未来；OPT 利用完整未来信息；FIFO 只看进入时间。")
                .append("帧数越少，缺页往往越多；但 FIFO 增加帧数时缺页次数反而可能上升，这就是 Belady 异常，可作为进一步实验。\n");
        return sb.toString();
    }
}
