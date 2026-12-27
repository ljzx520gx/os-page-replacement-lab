package edu.ysu.oslab.ui;

import javax.imageio.ImageIO;
import javax.swing.SwingUtilities;
import java.awt.Graphics2D;
import java.awt.image.BufferedImage;
import java.io.File;
import java.lang.reflect.Field;
import java.lang.reflect.Method;

/**
 * 开发期界面冒烟测试：真实创建 Swing 窗口，运行默认实验并保存离线截图，便于回归布局。
 * 不影响主程序；源代码和截图一起保存在项目 docs/。
 */
public final class UiSnapshotTool {
    public static void main(String[] args) throws Exception {
        File outDir = new File(args.length > 0 ? args[0] : "docs");
        if (!outDir.exists() && !outDir.mkdirs()) {
            throw new IllegalStateException("无法创建输出目录：" + outDir);
        }
        final PageLabFrame[] holder = new PageLabFrame[1];
        SwingUtilities.invokeAndWait(() -> {
            PageLabFrame frame = new PageLabFrame();
            frame.setVisible(true);
            frame.toFront();
            holder[0] = frame;
        });
        Thread.sleep(800);
        javax.swing.JTabbedPane tabs = (javax.swing.JTabbedPane) getField(holder[0], "tabs");
        javax.swing.JScrollPane dashScroll = (javax.swing.JScrollPane) tabs.getComponentAt(0);
        System.out.println("dashboard viewport position=" + dashScroll.getViewport().getViewPosition()
                + " extent=" + dashScroll.getViewport().getExtentSize()
                + " view=" + dashScroll.getViewport().getViewSize());
        capture(holder[0], new File(outDir, "ui-initial.png"));

        Field speedField = PageLabFrame.class.getDeclaredField("speedBox");
        speedField.setAccessible(true);
        @SuppressWarnings("unchecked")
        javax.swing.JComboBox<Object> speedBox = (javax.swing.JComboBox<Object>) speedField.get(holder[0]);
        Method start = PageLabFrame.class.getDeclaredMethod("startExperiment");
        start.setAccessible(true);
        SwingUtilities.invokeAndWait(() -> {
            speedBox.setSelectedIndex(3);
            try {
                start.invoke(holder[0]);
            } catch (ReflectiveOperationException e) {
                throw new RuntimeException(e);
            }
        });

        Field runningField = PageLabFrame.class.getDeclaredField("running");
        runningField.setAccessible(true);
        long deadline = System.currentTimeMillis() + 15_000;
        while (System.currentTimeMillis() < deadline) {
            final boolean[] running = new boolean[1];
            SwingUtilities.invokeAndWait(() -> {
                try {
                    running[0] = runningField.getBoolean(holder[0]);
                } catch (IllegalAccessException e) {
                    throw new RuntimeException(e);
                }
            });
            if (!running[0]) {
                break;
            }
            Thread.sleep(120);
        }
        Thread.sleep(700);

        SwingUtilities.invokeAndWait(() -> tabs.setSelectedIndex(0));
        Thread.sleep(350);
        System.out.println("dashboard viewport position after finish=" + dashScroll.getViewport().getViewPosition());
        capture(holder[0], new File(outDir, "ui-dashboard.png"));

        SwingUtilities.invokeAndWait(() -> tabs.setSelectedIndex(1));
        Thread.sleep(350);
        capture(holder[0], new File(outDir, "ui-detail.png"));

        SwingUtilities.invokeAndWait(() -> tabs.setSelectedIndex(2));
        Thread.sleep(350);
        capture(holder[0], new File(outDir, "ui-report.png"));

        System.out.println("UI snapshots saved to " + outDir.getAbsolutePath());
        SwingUtilities.invokeAndWait(holder[0]::dispose);
        System.exit(0);
    }

    private static Object getField(Object target, String name) throws Exception {
        Field field = target.getClass().getDeclaredField(name);
        field.setAccessible(true);
        return field.get(target);
    }

    private static void capture(PageLabFrame frame, File file) throws Exception {
        SwingUtilities.invokeAndWait(() -> {
            try {
                BufferedImage image = new BufferedImage(frame.getWidth(), frame.getHeight(),
                        BufferedImage.TYPE_INT_RGB);
                Graphics2D g = image.createGraphics();
                frame.paintAll(g);
                g.dispose();
                ImageIO.write(image, "png", file);
                System.out.println("captured " + frame.getWidth() + "x" + frame.getHeight() + " -> " + file);
            } catch (Exception e) {
                throw new RuntimeException(e);
            }
        });
    }
}
