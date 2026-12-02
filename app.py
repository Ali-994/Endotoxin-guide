"""Endotoxin Limit & MVD Calculator — Streamlit app (Arabic / English), Gel-clot method.

Identity constants below appear everywhere in the app (hero, footer, summaries).
"""
import html
import re
import uuid

import streamlit as st

import design
import el_database as edb
import el_lookup as lookup
import elmvd as E

# ===================================================================== identity
VERSION = "3.2"
RELEASED = {"ar": "كانون الأول 2026", "en": "December 2026"}
YEAR = "2026"
AUTHOR_NAME = "Ali Al-Moustafa"
AUTHOR_TITLE = {
    "ar": "مستشار إدارة الجودة — الصناعات الدوائية",
    "en": "Quality Management Consultant — Pharmaceutical Manufacturing",
}
EMAIL = "ali994moustafa@gmail.com"
WHATSAPP_NUMBER = "963969435400"          # international format, digits only (used in the wa.me link)

LAMBDA_PRESETS = ["0.5", "0.25", "0.125", "0.06", "0.03"]   # common Gel-clot label sensitivities (EU/mL)
HIST_MAX = 30

st.set_page_config(
    page_title=f"EL & MVD Calculator — {AUTHOR_NAME}",
    page_icon="🧪",
    layout="centered",
)

# ===================================================================== i18n  (Arabic = no English terminology; unit/variable symbols stay)
T = {
    "title": ("حاسبة حد الذيفان الداخلي وأقصى تمديد صالح", "Endotoxin Limit & MVD Calculator"),
    "subtitle": (
        "أداة مرجعية لفحص الذيفانات الداخلية الجرثومية — مادة واحدة أو منتج مركّب أو مادة غير دستورية",
        "Reference tool for the Bacterial Endotoxins Test — single substance, combination product, or non-compendial substance",
    ),
    "method_name": ("🧬 طريقة التخثّر الهلامي", "🧬 Gel-Clot method"),
    "ref_usp": ("دستور الأدوية الأمريكي <85>", "USP <85>"),
    "ref_ph": ("دستور الأدوية الأوروبي 2.6.14", "Ph. Eur. 2.6.14"),
    "by_pre": ("من تطوير وملكية", "Developed and owned by"),
    "tab_single": ("🧪 مادة واحدة", "🧪 Single substance"),
    "tab_combo": ("⚗️ منتج مركّب", "⚗️ Combination"),
    "tab_dose": ("📐 غير دستورية", "📐 Non-compendial"),
    "tab_limits": ("📚 قائمة الحدود", "📚 Limits list"),
    "tab_log": ("🗂️ سجل الجلسة", "🗂️ Session log"),
    "tab_about": ("ℹ️ حول الأداة", "ℹ️ About"),
    # fields
    "substance_name": ("اسم المادة", "Substance name"),
    "name_lbl": ("اسم المادة — ابحث في القائمة أو اكتب اسمًا جديدًا", "Substance name — search the list or type a new name"),
    "name_ph": ("ابحث بالاسم الإنجليزي… أو اكتب اسمًا يدويًا", "Search the list… or type a name manually"),
    "el_lbl": ("حد الذيفان (EU لكل وحدة)", "EL — endotoxin limit (EU per unit)"),
    "unit_lbl": ("الوحدة", "Unit"),
    "conc_lbl": ("التركيز في 1 mL", "Concentration per 1 mL"),
    "conc_unit_lbl": ("وحدة التركيز", "Concentration unit"),
    "lambda_lbl": ("حساسية الكاشف λ (EU/mL)", "Lysate sensitivity λ (EU/mL)"),
    "lambda_custom": ("قيمة λ مخصّصة (EU/mL)", "Custom λ (EU/mL)"),
    "custom": ("مخصّص", "Custom"),
    "unit_word": ("وحدة", "Unit"),
    "ml_el_note": (
        "حد الذيفان محدد لكل mL، فهو نفسه الحد التشغيلي ولا حاجة إلى إدخال التركيز.",
        "The limit is already per mL, so it is the working limit itself — no concentration is needed.",
    ),
    # list lookup feedback
    "which_limit": ("لهذه المادة أكثر من حد — اختر الحد المناسب", "This substance has several limits — choose the one that applies"),
    "fill_ok": (
        "✅ من القائمة: «{raw}» — عُبّئ الحقل بـ {v} EU لكل {u}.",
        "✅ From the list: “{raw}” — the field was filled with {v} EU per {u}.",
    ),
    "fill_basis": (
        "الحد محسوب بالنسبة إلى «{b}» — عبّر عن التركيز على الأساس نفسه.",
        "The limit is expressed on the basis of “{b}” — express the concentration on the same basis.",
    ),
    "fill_note": ("ملاحظة من القائمة: {n}", "Note from the list: {n}"),
    "fill_note_en": ("ملاحظة من القائمة (بنصها الإنجليزي): {n}", "Note from the list: {n}"),
    "fill_modified": (
        "⚠️ عُدّلت القيمة أو الوحدة يدويًا ولم تعد مطابقة لما في القائمة.",
        "⚠️ The value or unit was edited manually and no longer matches the list.",
    ),
    "fill_radio": (
        "هذه المادة مستحضر شعاعي: حدها «{raw}» ويتوقف على أقصى حجم للجرعة V، وهذا خارج نطاق الأداة. احسب القيمة ثم أدخلها يدويًا.",
        "This is a radiopharmaceutical: its limit is “{raw}” and depends on the maximum dose volume V, which is outside this tool. Calculate it and enter it manually.",
    ),
    "fill_see": ("القائمة تحيل إلى مادة أخرى: «{raw}».", "The list refers to another entry: “{raw}”."),
    "fill_nolimit": (
        "لا يوجد حد منشور لهذه المادة في القائمة («{raw}»). أدخل القيمة يدويًا بعد التحقق.",
        "No limit is published for this substance in the list (“{raw}”). Enter the value manually after verifying.",
    ),
    "fill_unclear": (
        "وحدة الحد غير واضحة في القائمة («{raw}») فلم تُعبَّأ تلقائيًا. تحقّق ثم أدخل القيمة يدويًا.",
        "The unit is unclear in the list (“{raw}”), so it was not filled automatically. Verify and enter it manually.",
    ),
    # validation
    "err_invalid": ("قيمة غير صالحة — أدخل رقمًا (مثال: 0.125).", "Invalid value — enter a number (e.g. 0.125)."),
    "err_positive": ("يجب أن تكون القيمة أكبر من صفر.", "The value must be greater than zero."),
    "err_units": (
        "وحدتان غير متوافقتين: لا يمكن التحويل بين الوحدة الدولية أو المكافئ الملّي ووحدات الكتلة. استخدم الوحدة نفسها لحد الذيفان والتركيز.",
        "Incompatible units: Unit/mEq cannot be converted to a mass unit. Use the same unit for EL and concentration.",
    ),
    "hint_fill": ("أدخل كل الحقول المطلوبة لعرض النتيجة.", "Fill in all required fields to see the result."),
    # results
    "disclaimer": (
        "⚠️ أداة مرجعية مساعدة غير مُتحقَّق منها. تحقّق من قيمة حد الذيفان من الدستور الدوائي أو نشرة المنتج، وراجع النتيجة بشكل مستقل قبل اعتمادها في أي وثيقة تصنيع دوائي.",
        "⚠️ Non-validated reference aid. Verify the EL value against the monograph or product insert and check the result independently before using it in any GMP record.",
    ),
    "wl_lbl": ("الحد التشغيلي (EU/mL)", "Working limit (EU/mL)"),
    "mvd_lbl": ("أقصى تمديد صالح", "MVD"),
    "el_result": ("حد الذيفان الداخلي", "Endotoxin Limit (EL)"),
    "mvd_lt1": (
        "أقصى تمديد صالح أقل من 1: الحد التشغيلي أدنى من حساسية الكاشف λ، فلا يمكن فحص المنتج عند هذه الحساسية حتى دون تمديد. استخدم كاشفًا أعلى حساسية.",
        "MVD is below 1: the working limit is lower than the lysate sensitivity λ, so the product cannot be tested at this λ even undiluted. Use a more sensitive lysate.",
    ),
    "steps": ("خطوات الحساب", "Calculation steps"),
    "summary": ("ملخص الحساب (زر النسخ في الزاوية)", "Calculation summary (copy button in the corner)"),
    "save": ("💾 حفظ في سجل الجلسة", "💾 Save to session log"),
    "saved": ("تم الحفظ في سجل الجلسة", "Saved to session log"),
    "example": ("✨ تحميل مثال توضيحي", "✨ Load illustrative example"),
    "example_note": ("أسماء المواد وحدودها من القائمة، أما التراكيز فقيم توضيحية فقط.",
                     "Names and limits come from the list; the concentrations are illustrative only."),
    # single / combo / dose
    "single_title": ("حد الذيفان وأقصى تمديد صالح لمادة دستورية واحدة", "EL & MVD for a single compendial substance"),
    "single_hint": (
        "اكتب اسم المادة أو اختره من القائمة فيُعبَّأ حد الذيفان تلقائيًا، أو أدخل القيمة يدويًا إن كانت المادة غير موجودة.",
        "Type or pick the substance and its EL is filled in automatically — or enter the value manually if it is not in the list.",
    ),
    "combo_title": ("منتج متعدد المكوّنات", "Multi-ingredient product"),
    "combo_hint": (
        "لكل مكوّن: اختره من القائمة أو أدخل قيمه يدويًا. يُحدَّد المكوّن المتحكّم تلقائيًا (أصغر قيمة EU/mL).",
        "For each ingredient: pick it from the list or enter its values manually. The controlling ingredient (smallest EU/mL) is identified automatically.",
    ),
    "component": ("المكوّن", "Component"),
    "add_comp": ("➕ إضافة مكوّن", "➕ Add component"),
    "remove_comp": ("➖ حذف المكوّن الأخير", "➖ Remove last component"),
    "incomplete": (
        "المكوّن #{i} غير مكتمل أو غير صالح — أكمله أو امسح حقوله. لا تظهر النتيجة قبل ذلك كي لا يُسقَط مكوّن متحكّم دون قصد.",
        "Component #{i} is incomplete or invalid — complete it or clear its fields. No result is shown until then, so a controlling component can't be dropped silently.",
    ),
    "included": ("عدد المكوّنات المحتسبة: {n}", "Components included: {n}"),
    "col_comp": ("المكوّن", "Component"),
    "col_el": ("حد الذيفان", "EL"),
    "col_conc": ("التركيز / mL", "Conc. / mL"),
    "col_euml": ("EU/mL الفعلية", "Effective EU/mL"),
    "col_status": ("الحالة", "Status"),
    "controlling": ("✓ متحكّم", "✓ Controlling"),
    "controlling_short": ("المتحكّم", "controlling"),
    "comboWarn": (
        "المكوّنات غير المتحكّمة تقع ضمن حدّها طالما التُزم بالحد التشغيلي للمكوّن المتحكّم.",
        "Non-controlling components stay within their own limits as long as the controlling component's working limit is met.",
    ),
    "dose_title": ("حد الذيفان بالجرعة لمادة غير دستورية", "Dose-based EL for a non-compendial substance"),
    "dose_hint": (
        "حد الذيفان = K ÷ M — حيث K ثابت يتبع مسار الإعطاء، وM أقصى جرعة لكل كغ في أي ساعة واحدة.",
        "EL = K ÷ M — where K depends on the route and M is the maximum dose per kg in any single hour.",
    ),
    "substance_free": ("اسم المادة", "Substance name"),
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
    "conc_opt": (
        "تركيز المادة في المنتج لكل mL (اختياري — لحساب الحد التشغيلي وأقصى تمديد صالح)",
        "Substance concentration per mL (optional — for working limit and MVD)",
    ),
    "ml_note": (
        "الجرعة بوحدة mL: النتيجة هي حد الذيفان مباشرة بوحدة EU/mL، وهي نفسها الحد التشغيلي.",
        "Dose in mL: the result is EL directly in EU/mL, which is also the working limit.",
    ),
    "dose_need_conc": (
        "أدخل التركيز لعرض الحد التشغيلي وأقصى تمديد صالح.",
        "Enter the concentration to see the working limit and MVD.",
    ),
    # limits list tab
    "lim_title": ("قائمة الحدود المرجعية", "Reference limits list"),
    "lim_hint": (
        "ابحث بالاسم الإنجليزي للمادة — البحث لا يتأثر بحالة الأحرف ولا بترتيب الكلمات. تُستخدم هذه القائمة لتعبئة حد الذيفان تلقائيًا في تبويبي «مادة واحدة» و«منتج مركّب».",
        "Search by substance name — case and word order don't matter. This list feeds the automatic EL fill in the “Single substance” and “Combination” tabs.",
    ),
    "lim_search": ("بحث بالاسم", "Search by name"),
    "lim_count": ("عدد النتائج: {n} من {total}", "Results: {n} of {total}"),
    "lim_none": ("لا توجد مادة بهذا الاسم في القائمة — يمكنك إدخالها يدويًا في تبويب الحساب.",
                 "No substance with this name in the list — you can enter it manually in a calculator tab."),
    "col_name": ("المادة", "Substance"),
    "col_limit": ("الحد كما ورد في القائمة", "Limit as printed in the list"),
    "col_auto": ("تعبئة تلقائية", "Auto-fill"),
    "lim_source": (
        "المصدر: قائمة «{s}». الحدود تتغير مع تحديث الدستور الدوائي؛ تحقّق دائمًا من النسخة الحالية قبل اعتمادها. علامة ✅ تعني أن الحد قابل للتعبئة التلقائية، وعلامة ✋ تعني أن عليك إدخاله يدويًا (مستحضر شعاعي، أو وحدة غير واضحة، أو لا حد منشور).",
        "Source: “{s}”. Limits change as the pharmacopoeia is revised — always verify against the current edition. ✅ = can be filled in automatically; ✋ = enter manually (radiopharmaceutical, unclear unit, or no published limit).",
    ),
    # log
    "log_title": ("سجل الجلسة", "Session log"),
    "log_hint": (
        "يُحفظ فقط أثناء هذه الجلسة ويُمسح عند تحديث الصفحة أو إغلاقها. لا يُرسَل شيء إلى أي خادم، وهو ليس سجلاً مضبوطًا وفق معايير سلامة البيانات.",
        "Kept for this session only — cleared when you refresh or close the page. Nothing is sent to a server, and it is not a controlled data-integrity record.",
    ),
    "log_empty": ("لا توجد حسابات محفوظة بعد.", "No saved calculations yet."),
    "log_clear": ("🧹 مسح الكل", "🧹 Clear all"),
    "log_delete": ("🗑️ حذف", "🗑️ Delete"),
    "type_single": ("مادة واحدة", "Single"),
    "type_combo": ("مركّب", "Combination"),
    "type_dose": ("غير دستورية", "Non-compendial"),
    # summary (copyable text follows the interface language; no direction marks inside)
    "sum_head": (
        "ملخص حساب فحص الذيفانات الداخلية الجرثومية (المرجع: دستور الأدوية الأمريكي <85>)",
        "Bacterial Endotoxins Test — calculation summary (ref.: USP <85>)",
    ),
    "sum_substance": ("المادة", "Substance"),
    "sum_method": ("الطريقة: التخثّر الهلامي", "Method: Gel-clot"),
    "sum_el": ("حد الذيفان", "Endotoxin Limit"),
    "sum_wl": ("الحد التشغيلي", "Working limit"),
    "sum_lam": ("حساسية الكاشف (λ)", "Lambda (λ)"),
    "sum_mvd": ("أقصى تمديد صالح", "MVD"),
    "sum_calc": ("خطوات الحساب:", "Calculation:"),
    "sum_nmt": ("لا يزيد عن", "NMT"),
    "sum_of": ("من", "of"),
    "sum_foot": (
        "حُسب بواسطة حاسبة حد الذيفان الداخلي وأقصى تمديد صالح v{v} ({a}) — أداة مرجعية غير مُتحقَّق منها؛ تحقّق قبل الاستخدام.",
        "Calculated with EL & MVD Calculator v{v} ({a}) — non-validated reference aid; verify before use.",
    ),
    # contact
    "wa": ("واتساب", "WhatsApp"),
    "mail": ("البريد الإلكتروني", "Email"),
    "copy": (
        "© {y} {a} — صاحب هذه الأداة ومطوّرها · الإصدار {v}",
        "© {y} {a} — author and owner of this tool · v{v}",
    ),
}

# Notes printed in the source list, translated for the Arabic interface (others are shown as printed).
NOTE_AR = {
    "if labeled sterile or processed into injectable": "إذا كانت المادة معنونة «معقّمة» أو تُعالج إلى شكل حقني",
    "if labeled sterile": "إذا كانت المادة معنونة «معقّمة»",
    "for parenterals": "للاستعمال الحقني",
    "for intrathecals": "للحقن داخل القراب الشوكي",
    "for rapid intravenous injection": "للحقن الوريدي السريع",
    "for continuous peripheral intravenous infusion": "للتسريب الوريدي المحيطي المستمر",
    "if used in injectable dosage form": "إذا استُخدمت في شكل صيدلاني حقني",
    "except when used in ophthalmic dosage forms": "ما عدا الأشكال الصيدلانية العينية",
}

# ---------------------------------------------------------------- bidi helpers (keep Latin symbols/units in place inside Arabic text)
_LRI, _PDI = "\u2066", "\u2069"
_LTR_RUN = re.compile(r"[A-Za-zλ0-9](?:[A-Za-zλ0-9 .,/=÷×<>%+\-:]*[A-Za-zλ0-9%>])?")


def bidi(s):
    return _LTR_RUN.sub(lambda m: f"{_LRI}{m.group(0)}{_PDI}", s)


def bidi_tpl(s):
    """bidi() for a str.format template: leaves {placeholders} untouched."""
    return "".join(p if p.startswith("{") else bidi(p) for p in re.split(r"(\{[^}]*\})", s))


def t(key, plain=False, **kw):
    s = T[key][0 if LANG == "ar" else 1]
    if LANG == "ar" and not plain:
        s = bidi_tpl(s)
    return s.format(**kw) if kw else s


def ts(key, **kw):
    """Text for copyable output (no direction marks)."""
    return t(key, plain=True, **kw)


def isol(x):
    """Isolate a dynamic Latin string (names, units) when it sits inside Arabic text."""
    return f"{_LRI}{x}{_PDI}" if LANG == "ar" else str(x)


def uname(u):
    """Display name of a unit in the selected language (symbols stay as symbols)."""
    return t("unit_word") if u == "Unit" else u


# ===================================================================== language (buttons: robust on every browser), design, hero
if "lang" not in st.session_state:
    st.session_state.lang = "en" if st.query_params.get("lang") == "en" else "ar"


def set_lang(code):
    st.session_state.lang = code
    st.query_params["lang"] = code


LANG = st.session_state.lang
_b1, _b2, _ = st.columns([1, 1, 4])
_b1.button("عربي", key="lang_ar", type="primary" if LANG == "ar" else "secondary", on_click=set_lang, args=("ar",), width="stretch")
_b2.button("English", key="lang_en", type="primary" if LANG == "en" else "secondary", on_click=set_lang, args=("en",), width="stretch")

st.markdown(design.CSS + (design.CSS_RTL if LANG == "ar" else ""), unsafe_allow_html=True)
st.markdown(
    design.hero(t("title"), t("subtitle"), [t("method_name"), t("ref_usp"), t("ref_ph")],
                t("by_pre"), AUTHOR_NAME, AUTHOR_TITLE[LANG]),
    unsafe_allow_html=True,
)

DB_NAMES = edb.names()


# ===================================================================== helpers
def num_field(label, key, positive=True, placeholder=""):
    """Text input parsed as a number. Returns (value, status): status ∈ empty | ok | bad."""
    raw = st.text_input(label, key=key, placeholder=placeholder)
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


def unit_select(label, key, options=E.CONC_UNITS):
    return st.selectbox(label, options, key=key, format_func=uname)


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
    lines = [ts("sum_head")]
    if name:
        lines.append(f"{ts('sum_substance')}: {name}")
    lines.append(ts("sum_method"))
    lines.append(f"{ts('sum_el')}: {el_line}")
    if wl is not None:
        lines += [
            f"{ts('sum_wl')}: {ts('sum_nmt')} {E.fmt(wl)} EU/mL",
            f"{ts('sum_lam')}: {E.fmt(lam)} EU/mL",
            f"{ts('sum_mvd')}: {E.fmt(mvd_val)}",
        ]
    lines.append(ts("sum_calc"))
    lines += [f"  {s}" for s in steps]
    lines.append(ts("sum_foot", v=VERSION, a=AUTHOR_NAME))
    return "\n".join(lines)


def show_result_block(prefix, kind, title, result_line, raw, wl, mvd_val, steps):
    """Common result panel: disclaimer, metrics, MVD warning, steps, summary, save."""
    st.divider()
    st.caption(t("disclaimer"))
    cols = st.columns(2)
    cols[0].metric(t("wl_lbl"), E.fmt(wl))
    cols[1].metric(t("mvd_lbl"), E.fmt(mvd_val))
    if mvd_val < 1:
        st.warning(t("mvd_lt1"))
    st.markdown(f"**{t('steps')}**")
    st.code("\n".join(steps), language=None)
    st.markdown(f"**{t('summary')}**")
    st.code(raw, language=None)
    st.button(t("save"), key=f"{prefix}_save", type="primary", on_click=save_entry,
              args=(kind, title, result_line, raw))


# ===================================================================== substance lookup (list search + manual name)
def _short(s, n=90):
    return s if len(s) <= n else s[: n - 1] + "…"


def show_fill_info(prefix, entry, idx):
    L = entry["limits"][idx]
    fs = st.session_state.get(f"{prefix}_fill") or {}
    if L["fill"]:
        same = (st.session_state.get(f"{prefix}_el", "").strip() == fs.get("el")
                and st.session_state.get(f"{prefix}_elu") == fs.get("unit"))
        if not same:
            st.warning(t("fill_modified"))
            return
        st.caption(t("fill_ok", raw=isol(L["raw"]), v=isol(E.fmt(L["value"], 6)), u=isol(uname(L["unit"]))))
        if L["basis"]:
            st.caption(t("fill_basis", b=isol(L["basis"])))
        if L["note"]:
            if LANG == "ar" and L["note"] in NOTE_AR:
                st.caption(t("fill_note", n=NOTE_AR[L["note"]]))
            else:
                st.caption(t("fill_note_en" if LANG == "ar" else "fill_note", n=isol(L["note"])))
    else:
        key = {"radio": "fill_radio", "see": "fill_see", "nolimit": "fill_nolimit"}.get(L["reason"], "fill_unclear")
        (st.info if L["reason"] in ("see", "nolimit") else st.warning)(t(key, raw=isol(L["raw"])))


def name_field(prefix):
    """Searchable name box (case-insensitive) fed by the list; typing a new name is allowed."""
    st.selectbox(
        t("name_lbl"), DB_NAMES, index=None, key=f"{prefix}_name", accept_new_options=True,
        placeholder=t("name_ph"), on_change=lookup.on_name_change, args=(st.session_state, prefix),
    )
    fs = st.session_state.get(f"{prefix}_fill")
    entry = edb.find(fs["name"]) if fs else None
    if entry:
        idx = 0
        if len(entry["limits"]) > 1:
            st.selectbox(
                t("which_limit"), list(range(len(entry["limits"]))), key=f"{prefix}_var",
                format_func=lambda i, en=entry: _short(en["limits"][i]["raw"]),
                on_change=lookup.on_variant_change, args=(st.session_state, prefix),
            )
            idx = min(st.session_state.get(f"{prefix}_var", 0), len(entry["limits"]) - 1)
        show_fill_info(prefix, entry, idx)
    return (st.session_state.get(f"{prefix}_name") or "").strip()


def el_phrase(el, el_u, nm, suffix=""):
    return f"{ts('sum_nmt')} {E.fmt(el)} EU/{el_u}" + (f" {ts('sum_of')} {nm}" if nm else "") + suffix


# ===================================================================== tab: single
def load_single_example():
    entry = edb.find("Ceftriaxone for Injection")
    st.session_state["s_name"] = entry["name"]
    lookup.apply_limit(st.session_state, "s", entry, 0)
    st.session_state.update(s_conc="100", s_cu="mg", s_lam_sel="0.125")


def tab_single():
    st.subheader(t("single_title"))
    st.caption(t("single_hint"))
    nm = name_field("s")
    c1, c2 = st.columns([3, 2])
    with c1:
        el, el_s = num_field(t("el_lbl"), "s_el")
    with c2:
        el_u = st.selectbox(t("unit_lbl"), E.EL_UNITS, key="s_elu", format_func=uname)
    need_conc = el_u != "mL"
    conc, conc_s, conc_u = None, "ok", "mg"
    if need_conc:
        c3, c4 = st.columns([3, 2])
        with c3:
            conc, conc_s = num_field(t("conc_lbl"), "s_conc")
        with c4:
            conc_u = unit_select(t("conc_unit_lbl"), "s_cu")
    else:
        st.caption(t("ml_el_note"))
    lam, lam_s = lambda_field("s")
    st.button(t("example"), key="s_ex", on_click=load_single_example, help=t("example_note"))

    if el is None or lam is None or (need_conc and conc is None):
        if "bad" not in (el_s, conc_s, lam_s):
            st.info(t("hint_fill"))
        return
    try:
        wl, c_conv = E.working_limit(el, el_u, conc, conc_u)
    except ValueError:
        st.error(t("err_units"))
        return
    mvd_val = E.mvd(wl, lam)
    steps = []
    if need_conc:
        if el_u != conc_u:
            steps.append(f"{E.fmt(conc)} {conc_u}/mL = {E.fmt(c_conv)} {el_u}/mL")
        steps.append(f"{E.fmt(el)} EU/{el_u} × {E.fmt(c_conv)} {el_u}/mL = {E.fmt(wl)} EU/mL")
    steps.append(f"{E.fmt(wl)} EU/mL ÷ {E.fmt(lam)} EU/mL = {E.fmt(mvd_val)}")
    raw = build_summary(nm, el_phrase(el, el_u, nm), wl, lam, mvd_val, steps)
    show_result_block("s", "single", nm or "—", f"{ts('sum_nmt')} {E.fmt(wl)} EU/mL · {E.fmt(mvd_val)}",
                      raw, wl, mvd_val, steps)


# ===================================================================== tab: combination
COMP_KEYS = ("name", "el", "elu", "conc", "cu", "var", "fill")


def _clear_comp(i):
    for k in COMP_KEYS:
        st.session_state.pop(f"c{i}_{k}", None)


def load_combo_example():
    for i in range(st.session_state.get("n_comp", 2)):
        _clear_comp(i)
    for i, (nm, conc, cu) in enumerate([("Cyanocobalamin Injection", "1000", "mcg"),
                                        ("Lidocaine Hydrochloride Injection", "20", "mg")]):
        entry = edb.find(nm)
        st.session_state[f"c{i}_name"] = entry["name"]
        lookup.apply_limit(st.session_state, f"c{i}", entry, 0)
        st.session_state[f"c{i}_conc"] = conc
        st.session_state[f"c{i}_cu"] = cu
    st.session_state.update(n_comp=2, c_lam_sel="0.125")


def add_comp():
    st.session_state.n_comp = st.session_state.get("n_comp", 2) + 1


def remove_comp():
    n = st.session_state.get("n_comp", 2)
    if n > 2:
        _clear_comp(n - 1)
        st.session_state.n_comp = n - 1


def tab_combo():
    st.subheader(t("combo_title"))
    st.caption(t("combo_hint"))
    n = st.session_state.setdefault("n_comp", 2)
    comps = []
    for i in range(n):
        with st.container(border=True):
            st.markdown(f"**{t('component')} #{i + 1}**")
            name = name_field(f"c{i}")
            a, b = st.columns([3, 2])
            with a:
                el, el_s = num_field(t("el_lbl"), f"c{i}_el")
            with b:
                el_u = st.selectbox(t("unit_lbl"), E.EL_UNITS, key=f"c{i}_elu", format_func=uname)
            need_conc = el_u != "mL"
            conc, conc_s, conc_u = None, "empty", "mg"
            if need_conc:
                a, b = st.columns([3, 2])
                with a:
                    conc, conc_s = num_field(t("conc_lbl"), f"c{i}_conc")
                with b:
                    conc_u = unit_select(t("conc_unit_lbl"), f"c{i}_cu")
            else:
                st.caption(t("ml_el_note"))
            comps.append(dict(i=i + 1, name=name, el=el, el_s=el_s, el_u=el_u, need_conc=need_conc,
                              conc=conc, conc_s=conc_s, conc_u=conc_u))
    b1, b2 = st.columns(2)
    b1.button(t("add_comp"), key="c_add", on_click=add_comp, width="stretch")
    b2.button(t("remove_comp"), key="c_rem", on_click=remove_comp, width="stretch", disabled=n <= 2)
    lam, lam_s = lambda_field("c")
    st.button(t("example"), key="c_ex", on_click=load_combo_example, help=t("example_note"))

    # A row is either fully empty (ignored) or fully valid. Anything else blocks the result.
    rows, blocked = [], False
    for c in comps:
        empty = c["el_s"] == "empty" and c["conc_s"] == "empty" and not c["name"]
        complete = c["el_s"] == "ok" and (not c["need_conc"] or c["conc_s"] == "ok")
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
            t("col_conc"): f"{E.fmt(r['conc'])} {r['conc_u']}" if r["need_conc"] else "—",
            t("col_euml"): E.fmt(r["euml"]),
            t("col_status"): t("controlling") if r is ctl else "—",
        }
        for r in rows
    ])
    steps = []
    if ctl["need_conc"]:
        if ctl["el_u"] != ctl["conc_u"]:
            steps.append(f"{E.fmt(ctl['conc'])} {ctl['conc_u']}/mL = {E.fmt(ctl['conv'])} {ctl['el_u']}/mL")
        steps.append(f"{E.fmt(ctl['el'])} EU/{ctl['el_u']} × {E.fmt(ctl['conv'])} {ctl['el_u']}/mL = {E.fmt(wl)} EU/mL")
    steps.append(f"{E.fmt(wl)} EU/mL ÷ {E.fmt(lam)} EU/mL = {E.fmt(mvd_val)}")
    el_line = el_phrase(ctl["el"], ctl["el_u"], ctl["label"], f" ({ts('controlling_short')})")
    raw = build_summary(ctl["label"], el_line, wl, lam, mvd_val, steps)
    title = " + ".join(r["label"] for r in rows)
    show_result_block("c", "combo", title,
                      f"{ctl['label']}: {ts('sum_nmt')} {E.fmt(wl)} EU/mL · {E.fmt(mvd_val)}",
                      raw, wl, mvd_val, steps)
    st.caption(t("comboWarn"))


# ===================================================================== tab: non-compendial (dose based)
def tab_dose():
    st.subheader(t("dose_title"))
    st.caption(t("dose_hint"))
    name = st.text_input(t("substance_free"), key="d_name")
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
        dose_u = st.selectbox(t("dose_unit"), E.EL_UNITS, key="d_du", format_func=uname)
    st.session_state.setdefault("d_w", "70")
    weight, w_s = num_field(t("weight"), "d_w")
    st.caption(t("weight_hint"))

    conc = None
    conc_u = dose_u if dose_u != "mL" else "mg"
    if dose_u != "mL":
        c3, c4 = st.columns([3, 2])
        with c3:
            conc, _ = num_field(t("conc_opt"), "d_conc")
        with c4:
            conc_u = unit_select(t("conc_unit_lbl"), "d_cu")
    else:
        st.caption(t("ml_note"))
    lam, _ = lambda_field("d")

    if k is None or dose is None or weight is None:
        if "bad" not in (k_s, dose_s, w_s):
            st.info(t("hint_fill"))
        return

    el, m = E.dose_based_el(k, dose, weight)
    nm = name.strip()
    steps = [
        f"M = {E.fmt(dose)} {dose_u} ÷ {E.fmt(weight)} kg = {E.fmt(m)} {dose_u}/kg/hr",
        f"K ÷ M = {E.fmt(k)} EU/kg/hr ÷ {E.fmt(m)} {dose_u}/kg/hr = {E.fmt(el)} EU/{dose_u}",
    ]
    wl = mvd_val = None
    if dose_u == "mL":
        wl = el
    elif conc is not None:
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

    raw = build_summary(nm, el_phrase(el, dose_u, nm), wl, lam, mvd_val, steps)
    result_line = f"{ts('sum_nmt')} {E.fmt(el)} EU/{dose_u}" + (f" · {E.fmt(mvd_val)}" if mvd_val is not None else "")

    st.divider()
    st.metric(t("el_result"), f"{E.fmt(el)} EU/{dose_u}")
    if wl is None:
        st.info(t("dose_need_conc"))
        st.caption(t("disclaimer"))
        st.markdown(f"**{t('steps')}**")
        st.code("\n".join(steps), language=None)
        st.markdown(f"**{t('summary')}**")
        st.code(raw, language=None)
        st.button(t("save"), key="d_save", type="primary", on_click=save_entry,
                  args=("dose", nm or "—", result_line, raw))
    else:
        show_result_block("d", "dose", nm or "—", result_line, raw, wl, mvd_val, steps)


# ===================================================================== tab: limits list
def tab_limits():
    st.subheader(t("lim_title"))
    st.caption(t("lim_hint"))
    q = st.text_input(t("lim_search"), key="lim_q", placeholder="e.g. ceftriaxone, heparin, water")
    res = edb.search(q)
    st.caption(t("lim_count", n=len(res), total=len(DB_NAMES)))
    if not res:
        st.info(t("lim_none"))
    else:
        st.dataframe(
            [{
                t("col_name"): e["name"],
                t("col_limit"): "  |  ".join(L["raw"] for L in e["limits"]),
                t("col_auto"): "✅" if all(L["fill"] for L in e["limits"]) else "✋",
            } for e in res],
            hide_index=True, width="stretch", height=430,
        )
    st.caption(t("lim_source", s=edb.source()))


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


# ===================================================================== tab: about (structured HTML so Arabic keeps its direction)
ABOUT = {
    "ar": [
        ("ما هذه الأداة؟", [
            ("p", "أداة مجانية لحساب **حد الذيفان الداخلي** و**الحد التشغيلي** و**أقصى تمديد صالح** في فحص الذيفانات الداخلية الجرثومية بطريقة التخثّر الهلامي. من تطوير وملكية {a} — {r}."),
        ]),
        ("المعادلات", [
            ("formula", "حد الذيفان (EU لكل وحدة)", "EL = K ÷ M"),
            ("formula", "الحد التشغيلي (EU/mL)", "EL × C"),
            ("formula", "أقصى تمديد صالح", "(EL × C) ÷ λ"),
            ("ul", [
                "EL: حد الذيفان. K: ثابت يتبع مسار الإعطاء — 5 EU/kg/hr للحقن العادي و0.2 EU/kg/hr داخل القراب الشوكي.",
                "M: أقصى جرعة لكل كغ في أي ساعة واحدة. C: تركيز المادة في كل mL. λ: حساسية الكاشف.",
            ]),
        ]),
        ("قائمة الحدود والتعبئة التلقائية", [
            ("ul", [
                "في تبويبي «مادة واحدة» و«منتج مركّب» تبحث في اسم المادة ضمن قائمة تضم {n} مادة، والبحث لا يتأثر بحالة الأحرف.",
                "باختيار المادة يُعبَّأ حد الذيفان ووحدته تلقائيًا؛ وإن كان للمادة أكثر من حد فتختار الحد المناسب.",
                "يمكنك كتابة اسم غير موجود وإدخال القيمة يدويًا. والمستحضرات الشعاعية والقيم غير الواضحة تُدخل يدويًا.",
                "الحدود قد تتغير مع تحديث الدستور الدوائي، فتحقّق دائمًا من النسخة الحالية.",
            ]),
        ]),
        ("النطاق", [
            ("ul", [
                "مادة دستورية معروفة حد الذيفان، ومنتج متعدد المكوّنات (يُعتمد المكوّن الأشد تقييدًا)، ومادة غير دستورية بطريقة K ÷ M.",
                "الرموز والوحدات الدولية (EU وmg وmL وkg وλ) تبقى كما هي.",
                "خارج النطاق: الأجهزة الطبية ومنتجات الجرعة المستمرة الخاصة، وحساب المستحضرات الشعاعية.",
            ]),
        ]),
        ("المراجع", [
            ("ul", ["دستور الأدوية الأمريكي <85> — فحص الذيفانات الداخلية الجرثومية.", "دستور الأدوية الأوروبي 2.6.14 — الذيفانات الداخلية الجرثومية."]),
        ]),
        ("تنويه", [
            ("p", "أداة مرجعية مساعدة غير مُتحقَّق منها كنظام حاسوبي. المستخدم مسؤول عن التحقق من القيم المرجعية ومن النتائج قبل اعتمادها في أي وثيقة أو قرار جودة. لا تُحفظ أي بيانات على خادم."),
        ]),
    ],
    "en": [
        ("What is this tool?", [
            ("p", "A free tool to calculate **Endotoxin Limit (EL)**, **working limit** and **MVD** for the Bacterial Endotoxins test (Gel-clot method). Developed and owned by {a} — {r}."),
        ]),
        ("Formulas", [
            ("formula", "Endotoxin Limit (EU per unit)", "EL = K ÷ M"),
            ("formula", "Working limit (EU/mL)", "EL × C"),
            ("formula", "MVD", "(EL × C) ÷ λ"),
            ("ul", [
                "EL: endotoxin limit. K: depends on the route — 5 EU/kg/hr (standard parenteral), 0.2 EU/kg/hr (intrathecal).",
                "M: maximum dose per kg in any single hour. C: concentration of the substance per mL. λ: lysate sensitivity.",
            ]),
        ]),
        ("Limits list and automatic fill", [
            ("ul", [
                "In the “Single substance” and “Combination” tabs the substance name is searched in a list of {n} entries; the search ignores letter case.",
                "Picking a substance fills in its EL and unit; if it has several limits you choose the one that applies.",
                "You can type a name that isn't listed and enter the value manually. Radiopharmaceuticals and unclear values are entered manually.",
                "Limits change as the pharmacopoeia is revised — always verify against the current edition.",
            ]),
        ]),
        ("Scope", [
            ("ul", [
                "Compendial substance with a known EL, multi-ingredient product (most restrictive component governs), and non-compendial substance via K ÷ M.",
                "Out of scope: medical devices, special continuous-dose products, and the calculation for radiopharmaceuticals.",
            ]),
        ]),
        ("References", [
            ("ul", ["USP <85> Bacterial Endotoxins Test.", "Ph. Eur. 2.6.14 Bacterial Endotoxins."]),
        ]),
        ("Disclaimer", [
            ("p", "A non-validated reference aid. The user is responsible for verifying reference values and results before using them in any document or quality decision. No data is stored on a server."),
        ]),
    ],
}


def _inline(text):
    """Escape, apply **bold**, and isolate Latin runs when the page is Arabic."""
    s = html.escape(text, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    if LANG == "ar":
        parts = re.split(r"(<[^>]+>)", s)                       # never touch tags
        s = "".join(p if p.startswith("<") else bidi(p) for p in parts)
    return s


def about_html():
    fmt = dict(a=AUTHOR_NAME, r=AUTHOR_TITLE[LANG], n=len(DB_NAMES))
    out = [f'<div class="about" dir="{"rtl" if LANG == "ar" else "ltr"}">']
    for title, blocks in ABOUT[LANG]:
        out.append(f'<div class="sec"><h4>{_inline(title)}</h4>')
        for blk in blocks:
            if blk[0] == "p":
                out.append(f"<p>{_inline(blk[1].format(**fmt))}</p>")
            elif blk[0] == "ul":
                out.append("<ul>" + "".join(f"<li>{_inline(x.format(**fmt))}</li>" for x in blk[1]) + "</ul>")
            else:
                out.append(f'<div class="formula"><span class="f-name">{_inline(blk[1])}</span>'
                           f'<span class="f-expr">{html.escape(blk[2])}</span></div>')
        out.append("</div>")
    out.append("</div>")
    return "".join(out)


def tab_about():
    st.markdown(about_html(), unsafe_allow_html=True)
    st.caption(f"v{VERSION} — {RELEASED[LANG]}")


# ===================================================================== layout
tabs = st.tabs([t("tab_single"), t("tab_combo"), t("tab_dose"), t("tab_limits"), t("tab_log"), t("tab_about")])
for tab, fn in zip(tabs, (tab_single, tab_combo, tab_dose, tab_limits, tab_log, tab_about)):
    with tab:
        fn()

st.markdown(
    design.contact(AUTHOR_NAME, AUTHOR_TITLE[LANG], EMAIL, WHATSAPP_NUMBER, t("wa"), t("mail"),
                   t("copy", y=YEAR, a=AUTHOR_NAME, v=VERSION)),
    unsafe_allow_html=True,
)
