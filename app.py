"""Endotoxin Limit & MVD Calculator — Streamlit app (Arabic / English).

Author & owner: see AUTHOR_* constants below (edit them once, they appear everywhere).
"""
import uuid

import streamlit as st

import elmvd as E

# ===================================================================== identity
VERSION = "3.0"
RELEASED = "December 2026"
YEAR = "2026"
AUTHOR = {"ar": "علي", "en": "Ali"}                      # <- edit: your full name
AUTHOR_TITLE = {
    "ar": "مستشار إدارة الجودة — الصناعات الدوائية",
    "en": "Quality Management Consultant — Pharmaceutical Manufacturing",
}
CONTACT_URL = ""      # <- optional: website / email link (e.g. "https://yoursite.com" or "mailto:you@mail.com")

METHODS = ["Gel-clot", "Kinetic turbidimetric", "Kinetic chromogenic", "—"]
LAMBDA_PRESETS = ["0.5", "0.25", "0.125", "0.06", "0.03"]
DOSE_UNITS = ["mg", "mcg", "g", "Unit", "mL"]
HIST_MAX = 30

st.set_page_config(
    page_title=f"EL & MVD Calculator — {AUTHOR['en']}",
    page_icon="🧪",
    layout="centered",
)

# ===================================================================== i18n
T = {
    "title": ("حاسبة Endotoxin Limit و MVD", "Endotoxin Limit & MVD Calculator"),
    "subtitle": (
        "أداة مرجعية وفق USP <85> / Ph. Eur. 2.6.14 — مادة واحدة، منتج مركّب، أو مادة غير دستورية",
        "Reference tool per USP <85> / Ph. Eur. 2.6.14 — single substance, combination product, or non-compendial substance",
    ),
    "byline": ("من تطوير وملكية **{a}** — {t}", "Developed and owned by **{a}** — {t}"),
    "method": ("طريقة الفحص", "Test method"),
    "tab_single": ("مادة واحدة", "Single substance"),
    "tab_combo": ("منتج مركّب", "Combination"),
    "tab_dose": ("غير دستورية", "Non-compendial"),
    "tab_log": ("سجل الجلسة", "Session log"),
    "tab_about": ("حول الأداة", "About"),
    # fields
    "substance_name": ("اسم المادة", "Substance name"),
    "el_lbl": ("EL (EU لكل وحدة)", "EL (EU per unit)"),
    "unit_lbl": ("الوحدة", "Unit"),
    "conc_lbl": ("التركيز في 1 mL", "Concentration per 1 mL"),
    "conc_unit_lbl": ("وحدة التركيز", "Concentration unit"),
    "lambda_lbl": ("حساسية الكاشف λ (EU/mL)", "Lysate sensitivity λ (EU/mL)"),
    "lambda_custom": ("قيمة λ مخصّصة (EU/mL)", "Custom λ (EU/mL)"),
    "custom": ("مخصّص", "Custom"),
    # validation
    "err_invalid": ("قيمة غير صالحة — أدخل رقمًا (مثال: 0.125).", "Invalid value — enter a number (e.g. 0.125)."),
    "err_positive": ("يجب أن تكون القيمة أكبر من صفر.", "The value must be greater than zero."),
    "err_units": (
        "وحدتان غير متوافقتين: لا يمكن التحويل بين Unit ووحدات الكتلة. اختر وحدة تركيز مماثلة لوحدة EL.",
        "Incompatible units: Unit cannot be converted to a mass unit. Use the same unit for EL and concentration.",
    ),
    "hint_fill": ("أدخل كل الحقول المطلوبة لعرض النتيجة.", "Fill in all required fields to see the result."),
    # results
    "disclaimer": (
        "⚠️ أداة مرجعية غير مُتحقَّق منها (non-validated). تحقّق من قيمة EL من المونوغراف أو نشرة المنتج، وراجع النتيجة بشكل مستقل قبل اعتمادها في أي وثيقة GMP.",
        "⚠️ Non-validated reference aid. Verify the EL value against the monograph or product insert and check the result independently before using it in any GMP record.",
    ),
    "wl_lbl": ("الحد التشغيلي (EU/mL)", "Working limit (EU/mL)"),
    "mvd_lbl": ("MVD", "MVD"),
    "el_result": ("Endotoxin Limit (EL)", "Endotoxin Limit (EL)"),
    "mvd_lt1": (
        "MVD أقل من 1: الحد التشغيلي أدنى من حساسية الكاشف λ، فلا يمكن فحص المنتج عند هذا λ حتى دون تمديد. استخدم كاشفًا أعلى حساسية.",
        "MVD is below 1: the working limit is lower than the lysate sensitivity λ, so the product cannot be tested at this λ even undiluted. Use a more sensitive lysate.",
    ),
    "steps": ("خطوات الحساب", "Calculation steps"),
    "summary": ("ملخص الحساب (زر النسخ في الزاوية)", "Calculation summary (copy button in the corner)"),
    "save": ("حفظ في سجل الجلسة", "Save to session log"),
    "saved": ("تم الحفظ في سجل الجلسة", "Saved to session log"),
    "example": ("تحميل مثال توضيحي", "Load illustrative example"),
    "example_note": ("القيم في المثال توضيحية فقط وليست قيمًا مرجعية.", "Example values are illustrative only — not reference data."),
    # single / combo / dose titles
    "single_title": ("EL و MVD لمادة دستورية واحدة", "EL & MVD for a single compendial substance"),
    "single_hint": (
        "استخدمها عندما يكون EL معروفًا مسبقًا (من المونوغراف أو نشرة المنتج) ويحوي المنتج مادة فعالة واحدة.",
        "Use when EL is already known (monograph or product insert) and the product has a single active.",
    ),
    "combo_title": ("EL و MVD لمنتج متعدد المكوّنات", "EL & MVD for a multi-ingredient product"),
    "combo_hint": (
        "أدخل EL وتركيز كل مكوّن. يُحدَّد المكوّن المتحكم تلقائيًا (أصغر قيمة EU/mL).",
        "Enter the EL and concentration of each ingredient. The controlling ingredient (smallest EU/mL) is identified automatically.",
    ),
    "component": ("المكوّن", "Component"),
    "add_comp": ("➕ إضافة مكوّن", "➕ Add component"),
    "remove_comp": ("➖ حذف المكوّن الأخير", "➖ Remove last component"),
    "incomplete": (
        "المكوّن #{i} غير مكتمل أو غير صالح — أكمله أو امسح حقوله. لا تظهر النتيجة قبل ذلك كي لا يُسقَط مكوّن متحكم دون قصد.",
        "Component #{i} is incomplete or invalid — complete it or clear its fields. No result is shown until then, so a controlling component can't be dropped silently.",
    ),
    "included": ("عدد المكوّنات المحتسبة: {n}", "Components included: {n}"),
    "col_comp": ("المكوّن", "Component"),
    "col_el": ("EL", "EL"),
    "col_conc": ("التركيز / mL", "Conc. / mL"),
    "col_euml": ("EU/mL الفعلية", "Effective EU/mL"),
    "col_status": ("الحالة", "Status"),
    "controlling": ("✓ متحكم", "✓ Controlling"),
    "comboWarn": (
        "المكوّنات غير المتحكمة تقع ضمن حدّها طالما التُزم بالحد التشغيلي للمكوّن المتحكم.",
        "Non-controlling components stay within their own limits as long as the controlling component's working limit is met.",
    ),
    "dose_title": ("EL بالجرعة لمادة غير مدرجة في الدستور", "Dose-based EL for a non-compendial substance"),
    "dose_hint": ("EL = K ÷ M — حيث K حسب مسار الإعطاء، وM أقصى جرعة لكل كغ في أي ساعة واحدة.",
                  "EL = K ÷ M — where K depends on the route and M is the maximum dose per kg in any single hour."),
    "route": ("مسار الإعطاء", "Route of administration"),
    "route_par": ("حقن عادي (K = 5 EU/kg/hr)", "Standard parenteral (K = 5 EU/kg/hr)"),
    "route_it": ("داخل القراب الشوكي (K = 0.2 EU/kg/hr)", "Intrathecal (K = 0.2 EU/kg/hr)"),
    "route_custom": ("قيمة K مخصّصة", "Custom K"),
    "k_custom": ("قيمة K المخصّصة (EU/kg/hr)", "Custom K value (EU/kg/hr)"),
    "max_dose": ("أقصى جرعة في أي ساعة واحدة (وليس اليومية)", "Maximum dose in any single hour (not daily)"),
    "dose_unit": ("وحدة الجرعة", "Dose unit"),
    "weight": ("وزن الجسم (كغ)", "Body weight (kg)"),
    "weight_hint": (
        "70 كغ هو الافتراض المعتاد للبالغين. لمنتجات الأطفال وحديثي الولادة استخدم الوزن المناسب للفئة المستهدفة.",
        "70 kg is the usual adult default. For paediatric/neonatal products use the weight of the intended patient group.",
    ),
    "conc_opt": ("تركيز المادة في المنتج لكل mL (اختياري — لحساب الحد التشغيلي وMVD)",
                 "Substance concentration per mL (optional — for working limit and MVD)"),
    "ml_note": (
        "الجرعة بوحدة mL: النتيجة EL مباشرة بوحدة EU/mL، وهي نفسها الحد التشغيلي.",
        "Dose in mL: the result is EL directly in EU/mL, which is also the working limit.",
    ),
    "dose_need_conc": ("أدخل التركيز لعرض الحد التشغيلي وMVD.", "Enter the concentration to see the working limit and MVD."),
    # log
    "log_title": ("سجل الجلسة", "Session log"),
    "log_hint": (
        "يُحفظ فقط أثناء هذه الجلسة ويُمسح عند تحديث الصفحة أو إغلاقها. لا يُرسَل شيء إلى أي خادم، وليس سجلاً مضبوطًا بمعايير سلامة البيانات.",
        "Kept for this session only — cleared when you refresh or close the page. Nothing is sent to a server, and it is not a controlled data-integrity record.",
    ),
    "log_empty": ("لا توجد حسابات محفوظة بعد.", "No saved calculations yet."),
    "log_clear": ("مسح الكل", "Clear all"),
    "log_delete": ("حذف", "Delete"),
    "type_single": ("مادة واحدة", "Single"),
    "type_combo": ("مركّب", "Combination"),
    "type_dose": ("غير دستورية", "Non-compendial"),
}


def t(key, **kw):
    s = T[key][0 if LANG == "ar" else 1]
    return s.format(**kw) if kw else s


# ===================================================================== language & CSS
if "lang_choice" not in st.session_state:
    st.session_state.lang_choice = "English" if st.query_params.get("lang") == "en" else "عربي"

top_l, top_r = st.columns([1, 1])
with top_l:
    st.radio("Language", ["عربي", "English"], key="lang_choice", horizontal=True, label_visibility="collapsed")
LANG = "ar" if st.session_state.lang_choice == "عربي" else "en"
with top_r:
    method = st.selectbox(t("method"), METHODS, key="method")

CSS = """
<style>
html, body, [class*="css"], .stApp {font-family: "Segoe UI", Tahoma, "Noto Sans Arabic", system-ui, sans-serif;}
.block-container {max-width: 820px; padding-top: 2rem;}
input {unicode-bidi: plaintext;}
</style>
"""
CSS_RTL = """
<style>
[data-testid="stMain"], [data-testid="stMainBlockContainer"], .block-container {direction: rtl; text-align: right;}
[data-baseweb="tab-list"] {direction: rtl;}
[data-testid="stMetric"], [data-testid="stMetricLabel"] {direction: rtl; text-align: right;}
[data-testid="stCodeBlock"], pre, code {direction: ltr; text-align: left;}
</style>
"""
st.markdown(CSS + (CSS_RTL if LANG == "ar" else ""), unsafe_allow_html=True)

st.title(t("title"))
st.caption(t("subtitle"))
st.markdown(t("byline", a=AUTHOR[LANG], t=AUTHOR_TITLE[LANG]))


# ===================================================================== helpers
def num_field(label, key, positive=True, placeholder="", help=None):
    """Text input parsed as a number. Returns (value, status): status ∈ empty | ok | bad."""
    raw = st.text_input(label, key=key, placeholder=placeholder, help=help)
    v, status = E.parse_num(raw)
    if status == "invalid":
        st.error(t("err_invalid"))
        return None, "bad"
    if status == "ok" and positive and v <= 0:
        st.error(t("err_positive"))
        return None, "bad"
    return v, status


def lambda_field(prefix):
    opts = LAMBDA_PRESETS + ["custom"]
    st.session_state.setdefault(f"{prefix}_lam_sel", "0.125")
    sel = st.selectbox(
        t("lambda_lbl"), opts, key=f"{prefix}_lam_sel",
        format_func=lambda o: t("custom") if o == "custom" else o,
    )
    if sel != "custom":
        return float(sel), "ok"
    return num_field(t("lambda_custom"), f"{prefix}_lam_custom")


def save_entry(kind, title, result_line, raw):
    h = st.session_state.setdefault("history", [])
    h.insert(0, {"id": uuid.uuid4().hex, "type": kind, "title": title, "line": result_line, "raw": raw})
    del h[HIST_MAX:]
    st.toast(t("saved"))


def delete_entry(entry_id):
    st.session_state.history = [e for e in st.session_state.get("history", []) if e["id"] != entry_id]


def clear_history():
    st.session_state.history = []


def build_summary(name, el_line, wl, lam, mvd_val, steps):
    lines = ["Bacterial Endotoxins Test — calculation summary (ref.: USP <85>)"]
    if name:
        lines.append(f"Substance: {name}")
    if method != "—":
        lines.append(f"Method: {method}")
    lines.append(f"Endotoxin Limit: {el_line}")
    if wl is not None:
        lines += [f"Working limit: NMT {E.fmt(wl)} EU/mL", f"Lambda (λ): {E.fmt(lam)} EU/mL", f"MVD: {E.fmt(mvd_val)}"]
    lines.append("Calculation:")
    lines += [f"  {s}" for s in steps]
    lines.append(f"Calculated with EL & MVD Calculator v{VERSION} ({AUTHOR['en']}) — non-validated reference aid; verify before use.")
    return "\n".join(lines)


def show_result_block(prefix, kind, title, result_line, raw, wl, mvd_val, steps):
    """Common result panel: disclaimer, metrics, MVD warning, steps, summary, save."""
    st.divider()
    st.caption(t("disclaimer"))
    cols = st.columns(2)
    if wl is not None:
        cols[0].metric(t("wl_lbl"), E.fmt(wl))
        cols[1].metric(t("mvd_lbl"), E.fmt(mvd_val))
        if mvd_val < 1:
            st.warning(t("mvd_lt1"))
    st.markdown(f"**{t('steps')}**")
    st.code("\n".join(steps), language=None)
    st.markdown(f"**{t('summary')}**")
    st.code(raw, language=None)
    st.button(t("save"), key=f"{prefix}_save", on_click=save_entry, args=(kind, title, result_line, raw))


def unit_select(label, key, options=E.UNITS):
    return st.selectbox(label, options, key=key)


# ===================================================================== tab: single
def load_single_example():
    st.session_state.update(s_name="Substance A", s_el="2", s_elu="mg", s_conc="50", s_cu="mg", s_lam_sel="0.125")


def tab_single():
    st.subheader(t("single_title"))
    st.caption(t("single_hint"))
    name = st.text_input(t("substance_name"), key="s_name")
    c1, c2 = st.columns([3, 2])
    with c1:
        el, el_s = num_field(t("el_lbl"), "s_el")
    with c2:
        el_u = unit_select(t("unit_lbl"), "s_elu")
    c3, c4 = st.columns([3, 2])
    with c3:
        conc, conc_s = num_field(t("conc_lbl"), "s_conc")
    with c4:
        conc_u = unit_select(t("conc_unit_lbl"), "s_cu")
    lam, lam_s = lambda_field("s")
    st.button(t("example"), key="s_ex", on_click=load_single_example, help=t("example_note"))

    if el is None or conc is None or lam is None:
        if "bad" not in (el_s, conc_s, lam_s):
            st.info(t("hint_fill"))
        return
    try:
        wl, c_conv = E.working_limit(el, el_u, conc, conc_u)
    except ValueError:
        st.error(t("err_units"))
        return
    mvd_val = E.mvd(wl, lam)
    nm = name.strip()
    steps = []
    if el_u != conc_u:
        steps.append(f"{E.fmt(conc)} {conc_u}/mL = {E.fmt(c_conv)} {el_u}/mL")
    steps.append(f"{E.fmt(el)} EU/{el_u} × {E.fmt(c_conv)} {el_u}/mL = {E.fmt(wl)} EU/mL")
    steps.append(f"{E.fmt(wl)} EU/mL ÷ {E.fmt(lam)} EU/mL = {E.fmt(mvd_val)}")
    el_line = f"NMT {E.fmt(el)} EU/{el_u}" + (f" of {nm}" if nm else "")
    raw = build_summary(nm, el_line, wl, lam, mvd_val, steps)
    show_result_block("s", "single", nm or "—", f"NMT {E.fmt(wl)} EU/mL · MVD {E.fmt(mvd_val)}",
                      raw, wl, mvd_val, steps)


# ===================================================================== tab: combination
COMP_KEYS = ("name", "el", "elu", "conc", "cu")


def load_combo_example():
    for i in range(2, st.session_state.get("n_comp", 2)):
        for k in COMP_KEYS:
            st.session_state.pop(f"c{i}_{k}", None)
    st.session_state.update(
        n_comp=2,
        c0_name="Substance A", c0_el="2", c0_elu="mg", c0_conc="50", c0_cu="mg",
        c1_name="Substance B", c1_el="0.5", c1_elu="mcg", c1_conc="1000", c1_cu="mcg",
        c_lam_sel="0.125",
    )


def add_comp():
    st.session_state.n_comp = st.session_state.get("n_comp", 2) + 1


def remove_comp():
    n = st.session_state.get("n_comp", 2)
    if n > 2:
        for k in COMP_KEYS:
            st.session_state.pop(f"c{n - 1}_{k}", None)
        st.session_state.n_comp = n - 1


def tab_combo():
    st.subheader(t("combo_title"))
    st.caption(t("combo_hint"))
    n = st.session_state.setdefault("n_comp", 2)
    comps = []
    for i in range(n):
        with st.container(border=True):
            st.markdown(f"**{t('component')} #{i + 1}**")
            name = st.text_input(t("substance_name"), key=f"c{i}_name")
            a, b = st.columns([3, 2])
            with a:
                el, el_s = num_field(t("el_lbl"), f"c{i}_el")
            with b:
                el_u = unit_select(t("unit_lbl"), f"c{i}_elu")
            a, b = st.columns([3, 2])
            with a:
                conc, conc_s = num_field(t("conc_lbl"), f"c{i}_conc")
            with b:
                conc_u = unit_select(t("conc_unit_lbl"), f"c{i}_cu")
            comps.append(dict(i=i + 1, name=name.strip(), el=el, el_s=el_s, el_u=el_u,
                              conc=conc, conc_s=conc_s, conc_u=conc_u))
    b1, b2 = st.columns(2)
    b1.button(t("add_comp"), key="c_add", on_click=add_comp, use_container_width=True)
    b2.button(t("remove_comp"), key="c_rem", on_click=remove_comp, use_container_width=True, disabled=n <= 2)
    lam, lam_s = lambda_field("c")
    st.button(t("example"), key="c_ex", on_click=load_combo_example, help=t("example_note"))

    # Completeness: a row is either fully empty (ignored) or fully valid. Anything else blocks the result.
    rows, blocked = [], False
    for c in comps:
        empty = c["el_s"] == "empty" and c["conc_s"] == "empty" and not c["name"]
        complete = c["el_s"] == "ok" and c["conc_s"] == "ok"
        if empty:
            continue
        if not complete:
            st.error(t("incomplete", i=c["i"]))
            blocked = True
            continue
        try:
            euml, conv = E.working_limit(c["el"], c["el_u"], c["conc"], c["conc_u"])
        except ValueError:
            st.error(f"#{c['i']}: " + t("err_units"))
            blocked = True
            continue
        rows.append({**c, "euml": euml, "conv": conv, "label": c["name"] or f"#{c['i']}"})
    if blocked:
        return
    if not rows or lam is None:
        if lam_s != "bad":
            st.info(t("hint_fill"))
        return

    rows.sort(key=lambda r: r["euml"])
    ctl = rows[0]
    wl = ctl["euml"]
    mvd_val = E.mvd(wl, lam)

    st.divider()
    st.caption(t("included", n=len(rows)))
    st.table([
        {
            t("col_comp"): r["label"],
            t("col_el"): f"{E.fmt(r['el'])} EU/{r['el_u']}",
            t("col_conc"): f"{E.fmt(r['conc'])} {r['conc_u']}",
            t("col_euml"): E.fmt(r["euml"]),
            t("col_status"): t("controlling") if r is ctl else "—",
        }
        for r in rows
    ])
    steps = []
    if ctl["el_u"] != ctl["conc_u"]:
        steps.append(f"{E.fmt(ctl['conc'])} {ctl['conc_u']}/mL = {E.fmt(ctl['conv'])} {ctl['el_u']}/mL")
    steps.append(f"{ctl['label']}: {E.fmt(ctl['el'])} EU/{ctl['el_u']} × {E.fmt(ctl['conv'])} {ctl['el_u']}/mL = {E.fmt(wl)} EU/mL")
    steps.append(f"{E.fmt(wl)} EU/mL ÷ {E.fmt(lam)} EU/mL = {E.fmt(mvd_val)}")
    el_line = f"NMT {E.fmt(ctl['el'])} EU/{ctl['el_u']} of {ctl['label']} (controlling)"
    raw = build_summary(ctl["label"], el_line, wl, lam, mvd_val, steps)
    title = " + ".join(r["label"] for r in rows)
    show_result_block("c", "combo", title, f"{ctl['label']}: NMT {E.fmt(wl)} EU/mL · MVD {E.fmt(mvd_val)}",
                      raw, wl, mvd_val, steps)
    st.caption(t("comboWarn"))


# ===================================================================== tab: non-compendial (dose based)
def tab_dose():
    st.subheader(t("dose_title"))
    st.caption(t("dose_hint"))
    name = st.text_input(t("substance_name"), key="d_name")
    route = st.selectbox(
        t("route"), ["par", "it", "custom"], key="d_route",
        format_func=lambda r: {"par": t("route_par"), "it": t("route_it"), "custom": t("route_custom")}[r],
    )
    if route == "custom":
        k, k_s = num_field(t("k_custom"), "d_k")
    else:
        k, k_s = (5.0 if route == "par" else 0.2), "ok"
    c1, c2 = st.columns([3, 2])
    with c1:
        dose, dose_s = num_field(t("max_dose"), "d_dose")
    with c2:
        dose_u = st.selectbox(t("dose_unit"), DOSE_UNITS, key="d_du")
    st.session_state.setdefault("d_w", "70")
    weight, w_s = num_field(t("weight"), "d_w")
    st.caption(t("weight_hint"))

    conc = lam = None
    conc_u = dose_u
    if dose_u != "mL":
        c3, c4 = st.columns([3, 2])
        with c3:
            conc, conc_s = num_field(t("conc_opt"), "d_conc")
        with c4:
            conc_u = unit_select(t("conc_unit_lbl"), "d_cu")
    else:
        st.caption(t("ml_note"))
    lam, lam_s = lambda_field("d")

    if k is None or dose is None or weight is None:
        if "bad" not in (k_s, dose_s, w_s):
            st.info(t("hint_fill"))
        return

    el, m = E.dose_based_el(k, dose, weight)
    nm = name.strip()
    steps = [
        f"M = {E.fmt(dose)} {dose_u} ÷ {E.fmt(weight)} kg = {E.fmt(m)} {dose_u}/kg/hr",
        f"EL = K ÷ M = {E.fmt(k)} EU/kg/hr ÷ {E.fmt(m)} {dose_u}/kg/hr = {E.fmt(el)} EU/{dose_u}",
    ]
    wl = mvd_val = None
    if dose_u == "mL":
        wl = el
        steps.append(f"Working limit = EL = {E.fmt(wl)} EU/mL")
    elif conc is not None and lam is not None:
        try:
            wl, c_conv = E.working_limit(el, dose_u, conc, conc_u)
        except ValueError:
            st.error(t("err_units"))
            return
        if dose_u != conc_u:
            steps.append(f"{E.fmt(conc)} {conc_u}/mL = {E.fmt(c_conv)} {dose_u}/mL")
        steps.append(f"{E.fmt(el)} EU/{dose_u} × {E.fmt(c_conv)} {dose_u}/mL = {E.fmt(wl)} EU/mL")
    if wl is not None and lam is not None:
        mvd_val = E.mvd(wl, lam)
        steps.append(f"{E.fmt(wl)} EU/mL ÷ {E.fmt(lam)} EU/mL = {E.fmt(mvd_val)}")
    else:
        wl = None

    el_line = f"NMT {E.fmt(el)} EU/{dose_u}" + (f" of {nm}" if nm else "")
    raw = build_summary(nm, el_line, wl, lam, mvd_val, steps)
    result_line = f"NMT {E.fmt(el)} EU/{dose_u}" + (f" · MVD {E.fmt(mvd_val)}" if mvd_val is not None else "")

    st.divider()
    st.metric(t("el_result"), f"{E.fmt(el)} EU/{dose_u}")
    if wl is None:
        st.info(t("dose_need_conc"))
        # still show EL steps and summary
        st.caption(t("disclaimer"))
        st.markdown(f"**{t('steps')}**")
        st.code("\n".join(steps), language=None)
        st.markdown(f"**{t('summary')}**")
        st.code(raw, language=None)
        st.button(t("save"), key="d_save", on_click=save_entry, args=("dose", nm or "—", result_line, raw))
    else:
        show_result_block("d", "dose", nm or "—", result_line, raw, wl, mvd_val, steps)


# ===================================================================== tab: session log
def tab_log():
    st.subheader(t("log_title"))
    st.caption(t("log_hint"))
    items = st.session_state.get("history", [])
    if not items:
        st.info(t("log_empty"))
        return
    st.button(t("log_clear"), key="log_clear", on_click=clear_history)
    label = {"single": t("type_single"), "combo": t("type_combo"), "dose": t("type_dose")}
    for it in items:
        with st.expander(f"{label[it['type']]} — {it['title']} — {it['line']}"):
            st.code(it["raw"], language=None)
            st.button(t("log_delete"), key=f"del_{it['id']}", on_click=delete_entry, args=(it["id"],))


# ===================================================================== tab: about
def tab_about():
    if LANG == "ar":
        st.markdown(
            f"""
### حول الأداة
أداة مجانية لحساب **Endotoxin Limit (EL)** و**الحد التشغيلي** و**MVD** لفحص Bacterial Endotoxins (LAL)، من تطوير وملكية **{AUTHOR['ar']}** — {AUTHOR_TITLE['ar']}.

**المعادلات**
"""
        )
    else:
        st.markdown(
            f"""
### About
A free tool to calculate **Endotoxin Limit (EL)**, **working limit** and **MVD** for the Bacterial Endotoxins (LAL) test. Developed and owned by **{AUTHOR['en']}** — {AUTHOR_TITLE['en']}.

**Formulas**
"""
        )
    st.code(
        "EL (EU/unit)          = K ÷ M        K = 5 EU/kg/hr (parenteral), 0.2 EU/kg/hr (intrathecal)\n"
        "                                     M = max dose per kg in any single hour\n"
        "Working limit (EU/mL) = EL × C       C = concentration of the substance per mL\n"
        "MVD                   = Working limit ÷ λ",
        language=None,
    )
    if LANG == "ar":
        st.markdown(
            """
**النطاق:** مادة دستورية معروفة EL، منتج متعدد المكوّنات (يُعتمد المكوّن الأشد تقييدًا)، ومادة غير دستورية بطريقة K ÷ M.

**خارج النطاق:** المستحضرات الشعاعية والأجهزة الطبية ومنتجات الجرعة المستمرة الخاصة. استخدم المرجع المعني مباشرة.

**المراجع:** USP <85> Bacterial Endotoxins Test · Ph. Eur. 2.6.14 Bacterial Endotoxins.

**تنويه:** هذه أداة مرجعية مساعدة غير مُتحقَّق منها كنظام حاسوبي. المستخدم مسؤول عن التحقق من القيم المرجعية ومن النتائج قبل اعتمادها في أي وثيقة أو قرار جودة. لا تُحفظ أي بيانات على خادم.
"""
        )
    else:
        st.markdown(
            """
**Scope:** compendial substance with a known EL, multi-ingredient product (most restrictive component governs), and non-compendial substance via K ÷ M.

**Out of scope:** radiopharmaceuticals, medical devices and special continuous-dose products. Use the relevant reference directly.

**References:** USP <85> Bacterial Endotoxins Test · Ph. Eur. 2.6.14 Bacterial Endotoxins.

**Disclaimer:** a non-validated reference aid. The user is responsible for verifying reference values and results before using them in any document or quality decision. No data is stored on a server.
"""
        )
    st.caption(f"v{VERSION} — {RELEASED}")
    if CONTACT_URL:
        st.markdown(f"[{'تواصل / إبلاغ عن خطأ' if LANG == 'ar' else 'Contact / report an issue'}]({CONTACT_URL})")


# ===================================================================== layout
tabs = st.tabs([t("tab_single"), t("tab_combo"), t("tab_dose"), t("tab_log"), t("tab_about")])
for tab, fn in zip(tabs, (tab_single, tab_combo, tab_dose, tab_log, tab_about)):
    with tab:
        fn()

st.divider()
if LANG == "ar":
    st.caption(f"© {YEAR} {AUTHOR['ar']} — صاحب هذه الأداة ومطوّرها · الإصدار {VERSION}")
else:
    st.caption(f"© {YEAR} {AUTHOR['en']} — author and owner of this tool · v{VERSION}")
