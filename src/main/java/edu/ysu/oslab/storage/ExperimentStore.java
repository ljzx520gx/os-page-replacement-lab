package edu.ysu.oslab.storage;

import edu.ysu.oslab.core.AddressUtils;
import edu.ysu.oslab.core.SimulationConfig;
import edu.ysu.oslab.core.SimulationRunner;
import edu.ysu.oslab.core.SimulationSummary;
import edu.ysu.oslab.core.StepRecord;

import java.io.BufferedWriter;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Locale;

/**
 * 实验档案导出：配置、汇总、逐次访问明细均可被 Excel/日志工具再次查询。
 * 采用 UTF-8 BOM，方便在 Windows Excel 中正确显示中文。
 */
public final class ExperimentStore {
    private ExperimentStore() {
    }

    public static void exportCsv(Path path, SimulationConfig config,
                                 List<SimulationRunner.Bundle> bundles) throws IOException {
        if (path.getParent() != null) {
            Files.createDirectories(path.getParent());
        }
        try (BufferedWriter w = Files.newBufferedWriter(path, StandardCharsets.UTF_8)) {
            w.write('\uFEFF');
            w.write("# 页序实验室实验记录 v1\n");
            w.write("# 地址位宽," + config.addressBits() + "\n");
            w.write("# 驻留页数," + config.frames() + "\n");
            w.write("# TLB启用," + config.tlbEnabled() + "\n");
            w.write("# 内存访问时间ns," + config.memoryNs() + "\n");
            w.write("# TLB访问时间ns," + config.tlbNs() + "\n");
            w.write("# 缺页处理时间ns," + config.faultNs() + "\n");
            w.write("# 访问序列," + csv(AddressUtils.joinHex(config.sequence(), config.addressBits())) + "\n");
            w.write("# 汇总\n");
            w.write("算法,缺页次数,缺页率,TLB命中率,总耗时ns,平均耗时ns\n");
            for (SimulationRunner.Bundle b : bundles) {
                SimulationSummary s = b.summary();
                String line = String.join(",",
                        csv(s.policy().displayName()),
                        Integer.toString(s.faults()),
                        String.format(Locale.ROOT, "%.4f", s.faultRate()),
                        String.format(Locale.ROOT, "%.4f", s.tlbHitRate()),
                        Long.toString(s.totalNs()),
                        String.format(Locale.ROOT, "%.2f", s.averageNs()));
                w.write(line + "\n");
            }
            w.write("\n# 逐次访问明细\n");
            w.write("算法,步骤,逻辑地址,页号,页内偏移,TLB启用,TLB结果,缺页,淘汰页,物理帧,物理地址,"
                    + "TLB访问ns,页表访问ns,缺页处理ns,重执行ns,数据访问ns,本次总耗时ns,累计耗时ns,判定依据\n");
            for (SimulationRunner.Bundle b : bundles) {
                for (StepRecord r : b.records()) {
                    String line = String.join(",",
                            csv(r.policy().displayName()),
                            Integer.toString(r.stepIndex() + 1),
                            AddressUtils.formatAddress(r.virtualAddress(), config.addressBits()),
                            Integer.toString(r.pageNumber()),
                            AddressUtils.formatShortHex(r.offset()),
                            Boolean.toString(r.tlbEnabled()),
                            !r.tlbEnabled() ? "关闭" : (r.tlbHit() ? "命中" : "未命中"),
                            r.pageFault() ? "是" : "否",
                            r.evictedPage() < 0 ? "-" : "P" + r.evictedPage(),
                            "F" + r.frameIndex(),
                            String.format(Locale.ROOT, "%04XH", r.physicalAddress()),
                            Long.toString(r.tlbAccessNs()),
                            Long.toString(r.pageTableAccessNs()),
                            Long.toString(r.faultHandlingNs()),
                            Long.toString(r.restartAccessNs()),
                            Long.toString(r.dataAccessNs()),
                            Long.toString(r.accessTimeNs()),
                            Long.toString(r.cumulativeNs()),
                            csv(r.decisionReason()));
                    w.write(line + "\n");
                }
            }
        }
    }

    private static String csv(String value) {
        if (value == null) {
            return "";
        }
        if (value.contains(",") || value.contains("\"") || value.contains("\n") || value.contains("\r")) {
            return "\"" + value.replace("\"", "\"\"") + "\"";
        }
        return value;
    }
}
