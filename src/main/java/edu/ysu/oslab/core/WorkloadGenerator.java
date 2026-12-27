package edu.ysu.oslab.core;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/**
 * 可复现的随机访问序列生成器。除了均匀随机，还支持两种有局部性的工作负载。
 */
public final class WorkloadGenerator {
    public enum Mode {
        UNIFORM("均匀随机（缺乏局部性）"),
        WORKING_SET("工作集切换（时间局部性）"),
        SEQUENTIAL("顺序扫描（空间局部性）");

        private final String label;

        Mode(String label) {
            this.label = label;
        }

        @Override
        public String toString() {
            return label;
        }
    }

    private WorkloadGenerator() {
    }

    public static List<Integer> generate(int count, int maxAddress, Mode mode, long seed) {
        if (count < 1) {
            throw new IllegalArgumentException("访问次数必须大于 0");
        }
        if (maxAddress < 0) {
            throw new IllegalArgumentException("地址上限不能为负");
        }
        Random random = new Random(seed);
        int maxPage = maxAddress >>> SimulationConfig.OFFSET_BITS;
        int totalPages = maxPage + 1;
        List<Integer> result = new ArrayList<>(count);
        switch (mode) {
            case UNIFORM -> {
                for (int i = 0; i < count; i++) {
                    result.add(randomAddress(random, maxPage));
                }
            }
            case WORKING_SET -> {
                int workingSet = Math.min(totalPages, Math.max(2, Math.min(8, totalPages / 3 + 2)));
                int base = random.nextInt(Math.max(1, totalPages - workingSet + 1));
                for (int i = 0; i < count; i++) {
                    if (i > 0 && i % 18 == 0) {
                        base = random.nextInt(Math.max(1, totalPages - workingSet + 1));
                    }
                    int page = random.nextDouble() < 0.86
                            ? base + random.nextInt(workingSet)
                            : random.nextInt(totalPages);
                    int offset = random.nextInt(SimulationConfig.PAGE_SIZE);
                    result.add(page * SimulationConfig.PAGE_SIZE + offset);
                }
            }
            case SEQUENTIAL -> {
                int page = random.nextInt(totalPages);
                for (int i = 0; i < count; i++) {
                    int offset = random.nextInt(SimulationConfig.PAGE_SIZE);
                    result.add(page * SimulationConfig.PAGE_SIZE + offset);
                    if (random.nextDouble() < 0.75) {
                        page = (page + 1) % totalPages;
                    }
                }
            }
            default -> throw new IllegalStateException("未知的工作负载类型");
        }
        return result;
    }

    public static List<Integer> generatedWithSpecifiedSeed(int count, int maxAddress, Mode mode, long seed) {
        return generate(count, maxAddress, mode, seed);
    }

    private static int randomAddress(Random random, int maxPage) {
        int page = random.nextInt(maxPage + 1);
        int offset = random.nextInt(SimulationConfig.PAGE_SIZE);
        return page * SimulationConfig.PAGE_SIZE + offset;
    }
}
