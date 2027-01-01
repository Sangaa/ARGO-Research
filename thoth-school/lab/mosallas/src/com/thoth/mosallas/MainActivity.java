package com.thoth.mosallas;

import android.app.Activity;
import android.graphics.Color;
import android.graphics.Typeface;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;

/** «مثلث تحوت»: مثلث باسكال تلمس فيه أي رقم فيقولك بيتكرر كام مرة. هدية أول 2027. */
public class MainActivity extends Activity {
    private TriView tri;
    private TextView info;
    private Button modeBtn;

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(Color.rgb(18, 20, 38));
        root.setPadding(dp(12), dp(12), dp(12), dp(8));
        root.setLayoutDirection(View.LAYOUT_DIRECTION_RTL);

        TextView title = new TextView(this);
        title.setText("مثلث تحوت");
        title.setTextColor(Color.rgb(255, 214, 102));
        title.setTextSize(24);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        title.setGravity(Gravity.CENTER);
        root.addView(title);

        TextView sub = new TextView(this);
        sub.setText("كل رقم = مجموع الاتنين اللي فوقه. المس أي رقم.");
        sub.setTextColor(Color.rgb(190, 195, 220));
        sub.setTextSize(14);
        sub.setGravity(Gravity.CENTER);
        root.addView(sub);

        info = new TextView(this);
        info.setTextColor(Color.WHITE);
        info.setTextSize(15);
        info.setGravity(Gravity.CENTER);
        info.setLines(4);
        info.setPadding(0, dp(6), 0, dp(6));
        root.addView(info);

        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(Gravity.CENTER);
        Button less = btn("صف أقل");
        Button more = btn("صف أكتر");
        modeBtn = btn("");
        row.addView(more);
        row.addView(less);
        row.addView(modeBtn);
        root.addView(row);

        tri = new TriView(this);
        root.addView(tri, new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, 0, 1f));

        TextView foot = new TextView(this);
        foot.setText("هدية من تحوت لعصام والبيت — أول يناير 2027");
        foot.setTextColor(Color.rgb(120, 125, 160));
        foot.setTextSize(11);
        foot.setGravity(Gravity.CENTER);
        root.addView(foot);

        more.setOnClickListener(v -> tri.setRows(tri.rows + 1));
        less.setOnClickListener(v -> tri.setRows(tri.rows - 1));
        modeBtn.setOnClickListener(v -> { tri.nextMode(); showMode(); });
        tri.listener = this::onPick;

        setContentView(root);
        showMode();
        info.setText("فيه رقم بيظهر 8 مرات، ولحد 10^18 هو الوحيد.\nتقدر تلاقيه؟ (زوّد الصفوف)");
    }

    private void showMode() {
        modeBtn.setText(tri.mod == 0 ? "لون: عادي" : "لون: باقي ÷ " + tri.mod);
    }

    private void onPick(long v, int here) {
        StringBuilder s = new StringBuilder();
        s.append("الرقم ").append(v).append("\n");
        s.append("ظاهر هنا ").append(Multiplicity.times(here));
        s.append("، ").append(Multiplicity.describe(v));
        String note = Multiplicity.note(v);
        if (note != null) s.append("\n").append(note);
        info.setText(s.toString());
    }

    private Button btn(String t) {
        Button b = new Button(this);
        b.setText(t);
        b.setAllCaps(false);
        b.setTextSize(14);
        b.setMinHeight(dp(48));
        return b;
    }

    private int dp(int v) {
        return Math.round(v * getResources().getDisplayMetrics().density);
    }
}
