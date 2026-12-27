package edu.ysu.oslab.core;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.BrokenBarrierException;
import java.util.concurrent.CyclicBarrier;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.ThreadFactory;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * 多线程同步实验调度器。
 *
 * <p>每个算法由一个独立工作线程执行一次“单步访问”。所有算法在每个访问步骤后用
 * CyclicBarrier 汇合，再由协调线程通知界面刷新，因此同一个步骤编号下各算法的输入地址完全一致。</p>
 */
public final class SimulationRunner {
    private final SimulationConfig config;
    private final List<Policy> policies;
    private final Listener listener;
    private final Object pauseLock = new Object();
    private boolean paused = false;
    private volatile boolean finished = false;

    public SimulationRunner(SimulationConfig config, List<Policy> policies, Listener listener) {
        if (policies.isEmpty()) {
            throw new IllegalArgumentException("至少选择一个算法");
        }
        this.config = config;
        this.policies = List.copyOf(policies);
        this.listener = listener;
    }

    public void start() {
        Thread coordinator = new Thread(this::run, "模拟协调线程");
        coordinator.setDaemon(true);
        coordinator.start();
    }

    public void pause() {
        synchronized (pauseLock) {
            paused = true;
        }
    }

    public void resume() {
        synchronized (pauseLock) {
            paused = false;
            pauseLock.notifyAll();
        }
    }

    public boolean isFinished() {
        return finished;
    }

    private void awaitWhilePaused() throws InterruptedException {
        synchronized (pauseLock) {
            while (paused) {
                pauseLock.wait();
            }
        }
    }

    private void run() {
        int workerCount = policies.size();
        int steps = config.sequence().size();
        AtomicInteger serial = new AtomicInteger(1);
        ThreadFactory factory = r -> {
            Thread t = new Thread(r, "置换工作线程-" + serial.getAndIncrement());
            t.setDaemon(true);
            return t;
        };
        ExecutorService pool = Executors.newFixedThreadPool(workerCount, factory);
        List<PageSimulator> simulators = new ArrayList<>();
        List<List<StepRecord>> recordsByPolicy = new ArrayList<>();
        for (Policy policy : policies) {
            simulators.add(new PageSimulator(config, policy));
            recordsByPolicy.add(new ArrayList<>());
        }

        CyclicBarrier startGate = new CyclicBarrier(workerCount + 1);
        CyclicBarrier endGate = new CyclicBarrier(workerCount + 1);
        List<Future<?>> futures = new ArrayList<>();
        for (int i = 0; i < workerCount; i++) {
            final int index = i;
            futures.add(pool.submit(() -> {
                try {
                    for (int step = 0; step < steps; step++) {
                        startGate.await();
                        StepRecord record = simulators.get(index).access(step);
                        recordsByPolicy.get(index).add(record);
                        endGate.await();
                    }
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                } catch (BrokenBarrierException e) {
                    // 协调线程结束时屏障会失效，工作线程安静退出。
                }
            }));
        }

        try {
            listener.onStarted();
            for (int step = 0; step < steps; step++) {
                awaitWhilePaused();
                if (config.stepDelayMs() > 0) {
                    Thread.sleep(config.stepDelayMs());
                }
                awaitWhilePaused();
                startGate.await();
                endGate.await();

                List<StepRecord> lastRecords = new ArrayList<>(workerCount);
                List<PageSimulator.LiveView> liveViews = new ArrayList<>(workerCount);
                for (int i = 0; i < workerCount; i++) {
                    lastRecords.add(recordsByPolicy.get(i).get(step));
                    liveViews.add(simulators.get(i).liveView());
                }
                listener.onTick(new Tick(step + 1, steps, lastRecords, liveViews));
            }
            for (Future<?> future : futures) {
                future.get(5, TimeUnit.SECONDS);
            }
            List<Bundle> bundles = new ArrayList<>();
            for (int i = 0; i < workerCount; i++) {
                bundles.add(new Bundle(policies.get(i), List.copyOf(recordsByPolicy.get(i)),
                        simulators.get(i).framesSnapshot()));
            }
            finished = true;
            listener.onFinished(bundles);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        } catch (Exception e) {
            listener.onError(e);
        } finally {
            pool.shutdownNow();
        }
    }

    public interface Listener {
        default void onStarted() {
        }

        default void onTick(Tick tick) {
        }

        default void onFinished(List<Bundle> bundles) {
        }

        default void onError(Throwable error) {
        }
    }

    public record Tick(int stepNumber, int totalSteps, List<StepRecord> lastRecords,
                       List<PageSimulator.LiveView> liveViews) {
    }

    public record Bundle(Policy policy, List<StepRecord> records, int[] finalFrames) {
        public SimulationSummary summary() {
            SimulationSummary raw = SimulationSummary.from(policy, records);
            int frames = finalFrames.length;
            return new SimulationSummary(raw.policy(), raw.steps(), frames, raw.faults(), raw.hits(),
                    raw.tlbEnabled(), raw.tlbHits(), raw.tlbMisses(), raw.totalNs());
        }
    }
}
