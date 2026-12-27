package edu.ysu.oslab.ui;

import edu.ysu.oslab.core.Policy;

import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.border.EmptyBorder;
import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Cursor;
import java.awt.Font;
import java.awt.FontMetrics;
import java.awt.GradientPaint;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.GraphicsEnvironment;
import java.awt.Insets;
import java.awt.RenderingHints;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import java.util.Arrays;

/**
 * 界面颜色、字体与小部件。全部为 JDK 自带的 Swing/AWT，无第三方依赖。
 */
public final class UiKit {
    public static final Color BG = new Color(244, 247, 251);
    public static final Color SURFACE = Color.WHITE;
    public static final Color INK = new Color(23, 35, 55);
    public static final Color MUTED = new Color(94, 109, 130);
    public static final Color BORDER = new Color(221, 229, 240);
    public static final Color PRIMARY = new Color(37, 99, 235);
    public static final Color PRIMARY_DARK = new Color(29, 78, 216);
    public static final Color GOOD = new Color(22, 163, 74);
    public static final Color WARN = new Color(217, 119, 6);
    public static final Color BAD = new Color(220, 38, 38);
    public static final Color SOFT = new Color(241, 245, 249);
    public static final String FONT_FAMILY;

    static {
        String[] candidates = {"Microsoft YaHei UI", "Microsoft YaHei", "PingFang SC",
                "Noto Sans CJK SC", "WenQuanYi Micro Hei", "SimHei", Font.SANS_SERIF};
        String chosen = Font.SANS_SERIF;
        String[] available = GraphicsEnvironment.getLocalGraphicsEnvironment().getAvailableFontFamilyNames();
        for (String candidate : candidates) {
            if (candidate.equals(Font.SANS_SERIF) || Arrays.asList(available).contains(candidate)) {
                chosen = candidate;
                break;
            }
        }
        FONT_FAMILY = chosen;
    }

    private UiKit() {
    }

    public static Font font(int style, int size) {
        return new Font(FONT_FAMILY, style, size);
    }

    public static Color policyColor(Policy policy) {
        return switch (policy) {
            case FIFO -> new Color(37, 99, 235);
            case LRU -> new Color(5, 150, 105);
            case LFU -> new Color(217, 119, 6);
            case OPT -> new Color(126, 34, 206);
            case CLOCK -> new Color(8, 145, 178);
        };
    }

    public static Color alpha(Color color, int alpha) {
        return new Color(color.getRed(), color.getGreen(), color.getBlue(), alpha);
    }

    public static JLabel label(String text, int style, int size, Color color) {
        JLabel label = new JLabel(text);
        label.setFont(font(style, size));
        label.setForeground(color);
        return label;
    }

    public static JPanel roundedPanel(java.awt.LayoutManager layout, Color background, int radius) {
        RoundedPanel panel = new RoundedPanel(layout, background, radius, null);
        panel.setOpaque(false);
        return panel;
    }

    public static JPanel borderedPanel(java.awt.LayoutManager layout, Color background, int radius, Color border) {
        RoundedPanel panel = new RoundedPanel(layout, background, radius, border);
        panel.setOpaque(false);
        return panel;
    }

    /**
     * 圆角面板：背景和描边自绘，子组件仍由 Swing 正常布局。
     */
    public static class RoundedPanel extends JPanel {
        private final Color background;
        private final int radius;
        private final Color border;

        public RoundedPanel(java.awt.LayoutManager layout, Color background, int radius, Color border) {
            super(layout);
            setOpaque(false);
            this.background = background;
            this.radius = radius;
            this.border = border;
        }

        @Override
        protected void paintComponent(Graphics g) {
            Graphics2D g2 = (Graphics2D) g.create();
            g2.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
            g2.setColor(background);
            g2.fillRoundRect(0, 0, getWidth(), getHeight(), radius, radius);
            if (border != null) {
                g2.setColor(border);
                g2.setStroke(new BasicStroke(1.2f));
                g2.drawRoundRect(0, 0, getWidth() - 1, getHeight() - 1, radius, radius);
            }
            g2.dispose();
            super.paintComponent(g);
        }
    }

    public static final class RoundedButton extends JButton {
        private final Color base;
        private final Color hover;
        private final Color pressed;

        public RoundedButton(String text, Color background, Color foreground) {
            super(text);
            this.base = background;
            this.hover = mix(background, Color.WHITE, 0.12);
            this.pressed = mix(background, Color.BLACK, 0.12);
            setForeground(foreground);
            setFont(font(Font.BOLD, 13));
            setFocusPainted(false);
            setBorderPainted(false);
            setContentAreaFilled(false);
            setOpaque(false);
            setCursor(Cursor.getPredefinedCursor(Cursor.HAND_CURSOR));
            setBorder(new EmptyBorder(9, 10, 9, 10));
            setMargin(new Insets(0, 0, 0, 0));
            setRolloverEnabled(true);
            addMouseListener(new MouseAdapter() {
                @Override
                public void mouseEntered(MouseEvent e) {
                    repaint();
                }

                @Override
                public void mouseExited(MouseEvent e) {
                    repaint();
                }
            });
        }

        private static Color mix(Color a, Color b, double ratio) {
            return new Color(
                    (int) Math.round(a.getRed() * (1 - ratio) + b.getRed() * ratio),
                    (int) Math.round(a.getGreen() * (1 - ratio) + b.getGreen() * ratio),
                    (int) Math.round(a.getBlue() * (1 - ratio) + b.getBlue() * ratio));
        }

        @Override
        protected void paintComponent(Graphics g) {
            Graphics2D g2 = (Graphics2D) g.create();
            g2.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
            Color fill;
            if (!isEnabled()) {
                fill = new Color(203, 213, 225);
            } else if (getModel().isPressed()) {
                fill = pressed;
            } else if (getModel().isRollover()) {
                fill = hover;
            } else {
                fill = base;
            }
            g2.setColor(fill);
            g2.fillRoundRect(0, 0, getWidth(), getHeight(), 18, 18);
            g2.dispose();
            super.paintComponent(g);
        }
    }

    public static final class GradientHeader extends JPanel {
        public GradientHeader() {
            super(new java.awt.BorderLayout());
            setOpaque(false);
            setPreferredSize(new java.awt.Dimension(0, 86));
            setBorder(new EmptyBorder(14, 24, 12, 24));
        }

        @Override
        protected void paintComponent(Graphics g) {
            Graphics2D g2 = (Graphics2D) g.create();
            g2.setPaint(new GradientPaint(0, 0, new Color(17, 36, 70),
                    getWidth(), getHeight(), new Color(29, 78, 139)));
            g2.fillRect(0, 0, getWidth(), getHeight());
            g2.setColor(new Color(96, 165, 250, 55));
            g2.fillOval(getWidth() - 250, -100, 360, 260);
            g2.setColor(new Color(255, 255, 255, 15));
            g2.fillOval(getWidth() - 130, 30, 180, 180);
            g2.dispose();
            super.paintComponent(g);
        }
    }
}
