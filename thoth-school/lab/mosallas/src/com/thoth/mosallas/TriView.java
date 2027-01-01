package com.thoth.mosallas;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.RectF;
import android.view.MotionEvent;
import android.view.View;

/** The triangle itself: draws rows, colours cells, finds every copy of the tapped number. */
public class TriView extends View {
    public interface PickListener { void pick(long value, int hereCount); }

    static final int MAX_ROWS = 60;           // C(60,30) still fits in a long
    static final long[][] C = new long[MAX_ROWS + 1][];
    static {
        for (int n = 0; n <= MAX_ROWS; n++) {
            C[n] = new long[n + 1];
            C[n][0] = C[n][n] = 1;
            for (int k = 1; k < n; k++) C[n][k] = C[n - 1][k - 1] + C[n - 1][k];
        }
    }
    static final int[] PALETTE = {
        Color.rgb(255, 214, 102), Color.rgb(102, 204, 255), Color.rgb(255, 128, 160),
        Color.rgb(140, 230, 150), Color.rgb(200, 160, 255), Color.rgb(255, 170, 90)
    };

    int rows = 14;
    int mod = 2;                               // 0 = plain, else colour by value mod m
    long selected = -1;
    PickListener listener;

    private final Paint fill = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint ring = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint text = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final RectF r = new RectF();
    private float cell, top;

    public TriView(Context c) {
        super(c);
        ring.setStyle(Paint.Style.STROKE);
        ring.setColor(Color.WHITE);
        text.setTextAlign(Paint.Align.CENTER);
    }

    void setRows(int n) {
        rows = Math.max(3, Math.min(MAX_ROWS, n));
        if (selected > 0 && listener != null) listener.pick(selected, countHere());
        invalidate();
    }

    void nextMode() {
        mod = (mod == 0) ? 2 : (mod >= 7 ? 0 : mod + 1);
        invalidate();
    }

    private float cx(int n, int k) { return getWidth() / 2f + (k - n / 2f) * cell; }
    private float cy(int n) { return top + n * cell * 0.87f + cell / 2f; }

    @Override
    protected void onDraw(Canvas cv) {
        cell = Math.min(getWidth() / (float) rows, getHeight() / (rows * 0.87f + 0.2f));
        top = 0;
        ring.setStrokeWidth(Math.max(2f, cell * 0.08f));
        for (int n = 0; n < rows; n++) {
            for (int k = 0; k <= n; k++) {
                long v = C[n][k];
                float x = cx(n, k), y = cy(n), h = cell * 0.46f;
                r.set(x - h, y - h, x + h, y + h);
                int col;
                if (mod == 0) col = Color.rgb(44, 48, 84);
                else col = (v % mod == 0) ? Color.rgb(32, 34, 60) : PALETTE[(int) (v % mod - 1) % PALETTE.length];
                if (v == selected) col = Color.rgb(255, 250, 235);
                fill.setColor(col);
                cv.drawRoundRect(r, cell * 0.18f, cell * 0.18f, fill);
                if (v == selected) cv.drawRoundRect(r, cell * 0.18f, cell * 0.18f, ring);
                String s = Long.toString(v);
                float ts = cell * 0.42f;
                if (s.length() > 2) ts = cell * 0.9f / s.length() * 1.6f;
                if (ts < 7f) continue;                    // too small to read: colour only
                text.setTextSize(ts);
                boolean dark = (v == selected) || (mod != 0 && v % mod != 0);
                text.setColor(dark ? Color.rgb(20, 20, 35) : Color.rgb(225, 228, 245));
                cv.drawText(s, x, y + ts * 0.35f, text);
            }
        }
    }

    @Override
    public boolean onTouchEvent(MotionEvent e) {
        if (e.getAction() != MotionEvent.ACTION_UP) return true;
        int n = Math.round((e.getY() - top - cell / 2f) / (cell * 0.87f));
        if (n < 0 || n >= rows) return true;
        int k = Math.round((e.getX() - getWidth() / 2f) / cell + n / 2f);
        if (k < 0 || k > n) return true;
        selected = C[n][k];
        int here = countHere();

        invalidate();
        if (listener != null) listener.pick(selected, here);
        return true;
    }

    private int countHere() {
        int h = 0;
        for (int i = 0; i < rows; i++) for (int j = 0; j <= i; j++) if (C[i][j] == selected) h++;
        return h;
    }
}
