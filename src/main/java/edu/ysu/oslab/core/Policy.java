package edu.ysu.oslab.core;

/**
 * 支持的页面置换策略。
 */
public enum Policy {
    FIFO("FIFO", "先进先出", "最早进入内存的页最先被淘汰；命中不会改变其进入顺序。"),
    LRU("LRU", "最近最少使用", "淘汰最长时间没有被访问的页。"),
    LFU("LFU", "最少使用", "淘汰本次驻留期间访问次数最少的页；并列时淘汰最久未使用，仍并列取页号小者。"),
    OPT("OPT", "最佳置换（Belady）", "淘汰未来最晚使用或不再使用的页；需要预知完整访问序列，作为理论参照。"),
    CLOCK("CLOCK", "时钟 / 二次机会", "循环扫描访问位为 0 的页；最近被访问过的页先获得第二次机会。");

    private final String displayName;
    private final String chineseName;
    private final String description;

    Policy(String displayName, String chineseName, String description) {
        this.displayName = displayName;
        this.chineseName = chineseName;
        this.description = description;
    }

    public String displayName() {
        return displayName;
    }

    public String chineseName() {
        return chineseName;
    }

    public String description() {
        return description;
    }

    public String title() {
        return displayName + " · " + chineseName;
    }
}
