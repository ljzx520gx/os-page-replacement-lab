package edu.ysu.oslab.core;

/**
 * 一次逻辑地址访问的完整快照。
 *
 * <p>时间拆分口径（默认 TLB 开、TLB 命中 10ns、一次内存访问 100ns、缺页处理 2000ns）：
 * TLB 命中 = TLB访问 + 数据访问 = 110ns；
 * TLB 未命中但页在内存 = TLB访问 + 访问页表 + 数据访问 = 210ns；
 * 缺页 = TLB访问 + 访问页表 + 缺页处理 + 重新执行时的 TLB访问 + 数据访问 = 2220ns。
 * 关闭 TLB 时没有 TLB 访问项，重新执行改为再次访问页表。</p>
 */
public record StepRecord(
        Policy policy,
        int stepIndex,
        int virtualAddress,
        int pageNumber,
        int offset,
        int frameIndex,
        int physicalAddress,
        boolean tlbEnabled,
        boolean tlbHit,
        boolean pageFault,
        int evictedPage,
        long tlbAccessNs,
        long pageTableAccessNs,
        long faultHandlingNs,
        long restartAccessNs,
        long dataAccessNs,
        long accessTimeNs,
        long cumulativeNs,
        String decisionReason
) {
}
