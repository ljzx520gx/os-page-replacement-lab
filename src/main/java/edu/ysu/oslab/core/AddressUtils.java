package edu.ysu.oslab.core;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.regex.Pattern;

/**
 * 十六进制地址的输入、校验和显示。
 */
public final class AddressUtils {
    private static final Pattern HEX = Pattern.compile("[0-9a-fA-F]+");//正则校验

    private AddressUtils() {
    }

    /**
     * 解析十六进制地址序列。允许的分隔符：空格、换行、逗号、中文逗号、分号、顿号。
     * 每个地址可以写成 0E8AH、0x0E8A、0E8A；本实验统一按十六进制解释，不把纯数字当作十进制。
     */
    public static List<Integer> parseSequence(String text, int addressBits) {
        if (text == null || text.isBlank()) {
            throw new IllegalArgumentException("请输入访问序列");
        }
        String[] tokens = text.trim().split("[\\s,，;；、]+");
        List<Integer> result = new ArrayList<>();
        int max = (1 << addressBits) - 1;//1的addressBits幂 再-1 =1 x addressBits
        for (String raw : tokens) {
            if (raw.isBlank()) {
                continue;
            }
            String s = raw.trim();
            if (s.endsWith("H") || s.endsWith("h")) {
                s = s.substring(0, s.length() - 1);
            }
            if (s.startsWith("0x") || s.startsWith("0X")) {
                s = s.substring(2);
            }
            if (s.isEmpty() || !HEX.matcher(s).matches()) {
                throw new IllegalArgumentException("无法识别的地址：“" + raw + "”。请输入十六进制地址，例如 0E8AH 或 0x0E8A。");
            }
            long value;
            try {
                value = Long.parseLong(s, 16);
            } catch (NumberFormatException ex) {
                throw new IllegalArgumentException("地址过长：“" + raw + "”");
            }
            if (value > max) {
                String hint = addressBits == 16
                        ? "当前是 16 位模式（页号 6 位）。若输入的是指导书示例 2，请把“地址位宽”改为 20 位扩展模式。"
                        : "当前是 20 位扩展模式（页号 10 位）。";
                throw new IllegalArgumentException("地址 “" + raw + "” 超过 " + addressBits + " 位范围。"
                        + hint);
            }
            result.add((int) value);
        }
        if (result.isEmpty()) {
            throw new IllegalArgumentException("访问序列中没有有效地址");
        }
        return result;
    }

    public static int pageOf(int address) {
        return address >>> SimulationConfig.OFFSET_BITS;
    }

    public static int offsetOf(int address) {
        return address & SimulationConfig.OFFSET_MASK;
    }

    public static int physicalAddress(int frameIndex, int offset) {
        return frameIndex * SimulationConfig.PAGE_SIZE + offset;
    }

    public static String formatAddress(int address, int addressBits) {
        int digits = addressBits == 16 ? 4 : 5;
        return String.format(Locale.ROOT, "%0" + digits + "XH", address);
    }

    public static String formatShortHex(int value) {
        return String.format(Locale.ROOT, "%04XH", value);
    }

    public static String joinHex(List<Integer> sequence, int addressBits) {
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < sequence.size(); i++) {
            if (i > 0) {
                sb.append(", ");
            }
            sb.append(formatAddress(sequence.get(i), addressBits));
        }
        return sb.toString();
    }
}
