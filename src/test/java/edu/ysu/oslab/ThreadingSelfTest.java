package edu.ysu.oslab;

import edu.ysu.oslab.core.AddressUtils;
import edu.ysu.oslab.core.Policy;
import edu.ysu.oslab.core.SimulationConfig;
import edu.ysu.oslab.core.SimulationRunner;
import edu.ysu.oslab.core.StepRecord;
import edu.ysu.oslab.storage.ExperimentStore;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;

/**
 * 验证每个算法都有独立工作线程、逐步骤同步、暂停/继续与最终汇总。
 */
public final class ThreadingSelfTest {
    public static void main(String[] args) throws Exception {
        List<Integer> sequence = AddressUtils.parseSequence(
                "0E8AH, 0AF4H, 0577H, 0DBAH, 12C5H, 07EAH, 0C58H, 1496H", 16);
        SimulationConfig config = new SimulationConfig(sequence, 16, 3, true, 100, 10, 2000, 70);
        CountDownLatch firstTick = new CountDownLatch(1);
        CountDownLatch finished = new CountDownLatch(1);
        List<SimulationRunner.Tick> ticks = new CopyOnWriteArrayList<>();
        List<SimulationRunner.Bundle> result = new CopyOnWriteArrayList<>();
        AtomicReference<Throwable> error = new AtomicReference<>();
        AtomicReference<SimulationRunner> holder = new AtomicReference<>();

        SimulationRunner runner = new SimulationRunner(config, List.of(Policy.values()),
                new SimulationRunner.Listener() {
                    @Override
                    public void onTick(SimulationRunner.Tick tick) {
                        ticks.add(tick);
                        if (tick.stepNumber() == 1) {
                            firstTick.countDown();
                        }
                    }

                    @Override
                    public void onFinished(List<SimulationRunner.Bundle> bundles) {
                        result.addAll(bundles);
                        finished.countDown();
                    }

                    @Override
                    public void onError(Throwable e) {
                        error.set(e);
                        finished.countDown();
                    }
                });
        holder.set(runner);
        runner.start();
        if (!firstTick.await(3, TimeUnit.SECONDS)) {
            throw new AssertionError("第一步骤没有在 3 秒内完成");
        }
        runner.pause();
        int ticksAtPause = ticks.size();
        Thread.sleep(260);
        if (ticks.size() != ticksAtPause) {
            throw new AssertionError("暂停后仍然产生新步骤：pause=" + ticksAtPause + ", now=" + ticks.size());
        }
        runner.resume();
        if (!finished.await(8, TimeUnit.SECONDS)) {
            throw new AssertionError("恢复后未在 8 秒内结束");
        }
        if (error.get() != null) {
            throw new AssertionError("后台线程异常", error.get());
        }
        assertEquals(8, ticks.size(), "总 tick 数");
        assertEquals(5, result.size(), "算法线程数");
        for (int i = 0; i < ticks.size(); i++) {
            SimulationRunner.Tick tick = ticks.get(i);
            assertEquals(i + 1, tick.stepNumber(), "步号连续");
            assertEquals(5, tick.lastRecords().size(), "每一步每个算法一条记录");
            assertEquals(5, tick.liveViews().size(), "每一步每个算法一个视图");
            var seen = new java.util.HashSet<Policy>();
            for (StepRecord r : tick.lastRecords()) {
                seen.add(r.policy());
                assertEquals(tick.lastRecords().get(0).virtualAddress(), r.virtualAddress(),
                        "同一步所有算法处理同一个逻辑地址");
            }
            assertEquals(5, seen.size(), "同一 tick 覆盖所有算法且不重复");
        }
        for (SimulationRunner.Bundle bundle : result) {
            assertEquals(8, bundle.records().size(), "每个算法的记录数");
            assertEquals(8, bundle.finalFrames().length == 3 ? 8 : -1, "最终帧数一致");
        }
        Path csv = Files.createTempFile("pagelab-selftest-", ".csv");
        try {
            ExperimentStore.exportCsv(csv, config, result);
            String persisted = Files.readString(csv, StandardCharsets.UTF_8);
            assertEquals(true, persisted.contains("逐次访问明细"), "CSV 包含逐次明细段");
            assertEquals(true, persisted.contains("LRU"), "CSV 包含算法列");
            assertEquals(true, persisted.contains(",110,"), "CSV 包含 TLB 命中的 110 ns 明细");
            assertEquals(true, persisted.contains(",2220,"), "CSV 包含缺页重执行的 2220 ns 明细");
            assertEquals(40L, persisted.lines().filter(l -> l.startsWith("FIFO,") || l.startsWith("LRU,")
                    || l.startsWith("LFU,") || l.startsWith("OPT,") || l.startsWith("CLOCK,")).count()
                    - 5, "CSV 明细行数（每个算法 8 条，扣掉 5 条汇总）");
        } finally {
            Files.deleteIfExists(csv);
        }
        System.out.println("ThreadingSelfTest passed: 5 worker threads, " + ticks.size()
                + " synchronized steps, pause/resume and CSV export verified");
    }

    private static void assertEquals(Object expected, Object actual, String what) {
        if (!java.util.Objects.equals(expected, actual)) {
            throw new AssertionError(what + ": expected=" + expected + ", actual=" + actual);
        }
    }
}
