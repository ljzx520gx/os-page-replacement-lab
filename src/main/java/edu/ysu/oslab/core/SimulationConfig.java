package edu.ysu.oslab.core;

import java.util.List;

/**
 * 一次实验的完整输入配置。
 */
public record SimulationConfig(
        List<Integer> sequence,
        int addressBits,
        int frames,
        boolean tlbEnabled,
        long memoryNs,
        long tlbNs,
        long faultNs,
        int stepDelayMs
) {
    public static final int OFFSET_BITS = 10;
    public static final int OFFSET_MASK = (1 << OFFSET_BITS) - 1;
    public static final int PAGE_SIZE = 1 << OFFSET_BITS;

    public SimulationConfig {
        sequence = List.copyOf(sequence);
        if (sequence.isEmpty()) {
            throw new IllegalArgumentException("访问序列不能为空");
        }
        if (addressBits != 16 && addressBits != 20) {
            throw new IllegalArgumentException("仅支持 16 位默认模式和 20 位扩展模式");
        }
        if (frames < 1 || frames > 64) {
            throw new IllegalArgumentException("驻留页数应在 1 到 64 之间");
        }
        if (memoryNs <= 0 || tlbNs <= 0 || faultNs < 0) {
            throw new IllegalArgumentException("访问时间必须为正数，缺页时间可为 0");
        }
        if (stepDelayMs < 0) {
            throw new IllegalArgumentException("步进延时不能为负");
        }
        int maxAddress = (1 << addressBits) - 1;
        for (int a : sequence) {
            if (a < 0 || a > maxAddress) {
                throw new IllegalArgumentException("地址 " + Integer.toHexString(a).toUpperCase()
                        + "H 超出当前 " + addressBits + " 位地址范围");
            }
        }
    }

    public int pageBits() {
        return addressBits - OFFSET_BITS;
    }

    public int pageCount() {
        return 1 << pageBits();
    }
}
