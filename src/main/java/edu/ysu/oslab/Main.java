package edu.ysu.oslab;

import edu.ysu.oslab.ui.PageLabFrame;

import javax.swing.SwingUtilities;
import javax.swing.UIManager;

/**
 * 程序入口：只依赖 JDK 自带的 Swing。
 */
public final class Main {
    public static void main(String[] args) {
        System.setProperty("awt.useSystemAAFontSettings", "on");
        System.setProperty("swing.aatext", "true");
        SwingUtilities.invokeLater(() -> {
            try {
                UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName());
            } catch (Exception ignored) {
                // 系统外观不可用时使用默认 Metal 外观，不影响功能。
            }
            PageLabFrame frame = new PageLabFrame();
            frame.setVisible(true);
        });
    }
}
