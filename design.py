"""Visual design (CSS + HTML snippets) for the EL & MVD Calculator."""
import html

_e = html.escape

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap');
:root{
  --ink:#0b1b3a; --muted:#5b6b86; --blue:#2563eb; --violet:#7c3aed; --teal:#0d9488;
  --grad:linear-gradient(135deg,#0d9488 0%,#2563eb 55%,#7c3aed 100%);
  --card:rgba(255,255,255,.88); --line:#dbe6f5;
}
.stApp{
  font-family:'Cairo','Segoe UI',Tahoma,system-ui,sans-serif; color:var(--ink);
  background:
    radial-gradient(900px 480px at 8% -8%, #c9f3ec 0%, transparent 60%),
    radial-gradient(800px 460px at 100% 0%, #dfe4ff 0%, transparent 58%),
    radial-gradient(700px 500px at 50% 112%, #efe3ff 0%, transparent 60%), #f6f9ff;
}
#MainMenu, footer, [data-testid="stDecoration"]{display:none!important}
[data-testid="stHeader"]{background:transparent}
.block-container{max-width:860px; padding-top:1.4rem; padding-bottom:3rem}
h1,h2,h3,h4,p,label,span,div{font-family:inherit}
h3{font-weight:800!important;color:var(--ink)}

/* ---------- hero ---------- */
.hero{position:relative;overflow:hidden;border-radius:28px;padding:34px 32px 30px;color:#fff;margin:14px 0 18px;
  background:linear-gradient(120deg,#0f766e,#2563eb 50%,#7c3aed 100%);background-size:200% 200%;animation:shift 14s ease infinite;
  box-shadow:0 26px 60px -22px rgba(79,70,229,.6)}
.hero:before{content:"";position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.2) 1px,transparent 1.4px);
  background-size:22px 22px;opacity:.55;-webkit-mask-image:linear-gradient(180deg,#000,transparent 88%);mask-image:linear-gradient(180deg,#000,transparent 88%)}
.orb{position:absolute;border-radius:50%;opacity:.55;animation:float 9s ease-in-out infinite}
.o1{width:230px;height:230px;right:-60px;top:-90px;background:radial-gradient(circle at 30% 30%,#fff,rgba(255,255,255,0) 70%)}
.o2{width:170px;height:170px;left:-45px;bottom:-75px;background:radial-gradient(circle at 60% 40%,#a5f3fc,rgba(165,243,252,0) 70%);animation-delay:-4s}
.hero-inner{position:relative;z-index:1}
.hero h1{font-size:2rem!important;font-weight:800!important;line-height:1.3!important;margin:12px 0 8px!important;padding:0!important;color:#fff!important}
.hero p{margin:0 0 6px;opacity:.93;font-size:1.02rem;line-height:1.75;color:#fff}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.chip{background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.38);padding:5px 13px;border-radius:999px;font-size:.82rem;font-weight:700;color:#fff}
.chip.hot{background:#fff;color:#0f766e;border-color:#fff;box-shadow:0 8px 18px -8px rgba(0,0,0,.35)}
.by{margin-top:14px;font-size:.93rem;opacity:.96;color:#fff}

/* ---------- tabs ---------- */
[data-baseweb="tab-list"]{gap:6px;background:rgba(255,255,255,.8);padding:6px;border-radius:18px;border:1px solid var(--line);
  box-shadow:0 12px 30px -20px rgba(37,99,235,.55);overflow-x:auto}
button[data-baseweb="tab"]{border-radius:13px;padding:10px 16px;height:auto;transition:all .2s;background:transparent}
button[data-baseweb="tab"] p{color:var(--muted);font-weight:700;margin:0}
button[data-baseweb="tab"]:hover{background:#eef4ff}
button[data-baseweb="tab"]:hover p{color:var(--blue)}
button[data-baseweb="tab"][aria-selected="true"]{background:var(--grad);box-shadow:0 10px 22px -10px rgba(37,99,235,.8)}
button[data-baseweb="tab"][aria-selected="true"] p{color:#fff}
[data-baseweb="tab-highlight"],[data-baseweb="tab-border"]{display:none!important}
[data-baseweb="tab-panel"]{background:var(--card);border:1px solid var(--line);border-radius:24px;padding:24px 22px!important;margin-top:14px;
  box-shadow:0 26px 54px -32px rgba(15,23,42,.4);animation:fadeUp .45s ease both}

/* ---------- inputs ---------- */
[data-testid="stWidgetLabel"] p{font-weight:700;color:#23365c}
[data-testid="stTextInput"] div[data-baseweb="input"],
[data-testid="stSelectbox"] div[data-baseweb="select"] > div{background:#fff!important;border:1.5px solid var(--line)!important;
  border-radius:14px!important;min-height:46px;transition:all .2s}
[data-testid="stTextInput"] div[data-baseweb="input"]:focus-within,
[data-testid="stSelectbox"] div[data-baseweb="select"] > div:focus-within{border-color:var(--blue)!important;box-shadow:0 0 0 4px rgba(37,99,235,.16)}
[data-testid="stTextInput"] input{color:var(--ink)!important;font-weight:600;unicode-bidi:plaintext}
[data-testid="stSelectbox"] div[data-baseweb="select"] *{color:var(--ink)}

/* ---------- buttons ---------- */
[data-testid="stBaseButton-primary"],[data-testid="stBaseButton-secondary"]{border-radius:14px;font-weight:800;padding:.65rem 1.2rem;
  transition:box-shadow .25s,background-position .5s,border-color .2s,filter .2s}
[data-testid="stBaseButton-primary"]{background:linear-gradient(120deg,#0d9488,#2563eb,#7c3aed);background-size:220% 100%;color:#fff;border:0;
  box-shadow:0 14px 28px -12px rgba(37,99,235,.8);animation:glow 3.4s ease-in-out infinite}
[data-testid="stBaseButton-primary"] p{color:#fff;font-weight:800}
[data-testid="stBaseButton-primary"]:hover{background-position:100% 0;filter:brightness(1.07);
  box-shadow:0 18px 38px -10px rgba(124,58,237,.85);color:#fff}
[data-testid="stBaseButton-primary"]:active{filter:brightness(.94);box-shadow:inset 0 3px 10px rgba(11,27,58,.35)}
[data-testid="stBaseButton-secondary"]{background:#fff;border:1.5px solid #c7d7f5}
[data-testid="stBaseButton-secondary"] p{color:var(--blue);font-weight:800}
[data-testid="stBaseButton-secondary"]:hover{border-color:var(--blue);background:linear-gradient(120deg,#eef6ff,#f3edff);
  box-shadow:0 14px 26px -14px rgba(37,99,235,.75)}
[data-testid="stBaseButton-secondary"]:active{background:#e4ecff;box-shadow:inset 0 2px 8px rgba(37,99,235,.25)}
[data-testid="stBaseButton-secondary"]:disabled{opacity:.5;box-shadow:none}

/* ---------- results ---------- */
[data-testid="stMetric"]{position:relative;overflow:hidden;background:linear-gradient(160deg,#fff,#f1f6ff);border:1px solid var(--line);
  border-radius:22px;padding:18px 22px;box-shadow:0 20px 40px -28px rgba(37,99,235,.7)}
[data-testid="stMetric"]:before{content:"";position:absolute;inset-block:0;inset-inline-start:0;width:6px;background:var(--grad)}
[data-testid="stMetricLabel"] p{font-weight:700;color:var(--muted)}
[data-testid="stMetricValue"]{font-weight:800;background:var(--grad);-webkit-background-clip:text;background-clip:text;
  -webkit-text-fill-color:transparent;color:transparent}
[data-testid="stMetricValue"] *{-webkit-text-fill-color:transparent}
[data-testid="stAlert"]{border-radius:16px}
[data-testid="stCode"],[data-testid="stCodeBlock"]{border-radius:16px;overflow:hidden;box-shadow:0 16px 32px -26px rgba(2,6,23,.9)}
pre{unicode-bidi:plaintext}
[data-testid="stExpander"]{border-radius:16px;border:1px solid var(--line);background:#fff}
[data-testid="stVerticalBlockBorderWrapper"]{border-radius:20px;border-color:var(--line)}
[data-testid="stTable"] table{border-radius:14px;overflow:hidden}
[data-testid="stTable"] th{background:#eef4ff;color:var(--ink)}
hr{border-color:#e3ebf8!important}

/* ---------- about ---------- */
.about{display:grid;gap:14px}
.sec{background:#fff;border:1px solid var(--line);border-radius:20px;padding:18px 22px;box-shadow:0 18px 38px -30px rgba(15,23,42,.5)}
.sec h4{margin:0 0 10px!important;padding:0!important;font-size:1.08rem!important;font-weight:800!important;color:var(--ink)!important;display:flex;align-items:center;gap:10px}
.sec h4:before{content:"";width:6px;height:20px;border-radius:6px;background:var(--grad);flex:none}
.sec p{margin:0 0 8px;line-height:1.95;color:#23365c}
.sec ul{margin:0;padding-inline-start:1.3rem}
.sec li{line-height:1.95;color:#23365c;margin-bottom:2px}
.formula{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px 14px;background:linear-gradient(135deg,#f3f8ff,#f6f0ff);
  border:1px dashed #c7d7f5;border-radius:14px;padding:10px 14px;margin:8px 0}
.formula .f-name{font-weight:700;color:var(--ink)}
.formula .f-expr{direction:ltr;unicode-bidi:isolate;font-family:ui-monospace,Menlo,Consolas,monospace;font-weight:700;color:#1d4ed8;
  background:#fff;border:1px solid var(--line);border-radius:10px;padding:4px 14px;white-space:nowrap}

/* ---------- contact card ---------- */
.contact{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:16px;padding:22px 24px;border-radius:26px;
  background:linear-gradient(135deg,#0b1b3a,#1b2a5c 58%,#3b2a7a);color:#fff;box-shadow:0 26px 52px -28px rgba(11,27,58,.95);margin-top:12px}
.contact .who b{font-size:1.12rem;color:#fff}
.contact .who span{display:block;opacity:.82;font-size:.86rem;margin-top:4px;color:#fff}
.btns{display:flex;flex-wrap:wrap;gap:10px}
.btn{display:inline-flex;align-items:center;gap:9px;padding:11px 19px;border-radius:14px;font-weight:800;text-decoration:none!important;color:#fff!important;
  transition:box-shadow .2s,filter .2s}
.btn svg{width:20px;height:20px;stroke:#fff;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.btn.wa{background:linear-gradient(135deg,#25d366,#0f9b7a);box-shadow:0 14px 26px -12px rgba(15,155,122,.95)}
.btn.mail{background:linear-gradient(135deg,#38bdf8,#4f46e5);box-shadow:0 14px 26px -12px rgba(79,70,229,.95)}
.btn:hover{filter:brightness(1.1);box-shadow:0 18px 34px -10px rgba(37,99,235,.9)}
.copy{text-align:center;color:var(--muted);font-size:.84rem;margin:16px 0 0}

@keyframes shift{0%{background-position:0% 50%}50%{background-position:100% 50%}100%{background-position:0% 50%}}
@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(16px)}}
@keyframes fadeUp{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@keyframes glow{0%,100%{box-shadow:0 14px 28px -12px rgba(37,99,235,.8)}50%{box-shadow:0 16px 34px -10px rgba(124,58,237,.85)}}
@media (max-width:640px){
  .hero{padding:24px 20px}.hero h1{font-size:1.5rem!important}
  button[data-baseweb="tab"]{padding:9px 12px}
  [data-baseweb="tab-panel"]{padding:18px 14px!important}
}
</style>
"""

CSS_RTL = """
<style>
[data-testid="stMain"],.block-container{direction:rtl;text-align:right}
[data-baseweb="tab-list"]{direction:rtl}
[data-testid="stCaptionContainer"],[data-testid="stAlert"],[data-testid="stMarkdownContainer"]{text-align:start}
[data-testid="stSelectbox"],[data-testid="stTextInput"]{direction:rtl}
[data-testid="stCode"],[data-testid="stCodeBlock"]{direction:ltr}
pre,code{text-align:start}
</style>
"""

_WA = '<svg viewBox="0 0 24 24"><path d="M21 11.5a8.5 8.5 0 0 1-12.6 7.4L3 20l1.2-5.2A8.5 8.5 0 1 1 21 11.5z"/><path d="M9 9.2c.3 2.2 2.6 4.5 4.8 4.8l1.2-1.2-1.8-1-.8.6c-.8-.4-1.5-1.1-1.9-1.9l.6-.8-1-1.8z"/></svg>'
_MAIL = '<svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="m3.5 7.5 8.5 6 8.5-6"/></svg>'


def hero(title, subtitle, chips, by_pre, name):
    chips_html = "".join(
        f'<span class="chip{" hot" if i == 0 else ""}">{_e(c)}</span>' for i, c in enumerate(chips)
    )
    return (
        '<div class="hero"><div class="orb o1"></div><div class="orb o2"></div><div class="hero-inner">'
        f'<div class="chips">{chips_html}</div><h1>{_e(title)}</h1><p>{_e(subtitle)}</p>'
        f'<div class="by">{_e(by_pre)} <b>{_e(name)}</b></div></div></div>'
    )


def contact(name, email, wa_number, wa_label, mail_label, copy_line):
    return (
        '<div class="contact">'
        f'<div class="who"><b>{_e(name)}</b></div>'
        '<div class="btns">'
        f'<a class="btn wa" href="https://wa.me/{_e(wa_number)}" target="_blank" rel="noopener">{_WA}{_e(wa_label)}</a>'
        f'<a class="btn mail" href="mailto:{_e(email)}">{_MAIL}{_e(mail_label)}</a>'
        '</div></div>'
        f'<div class="copy">{_e(copy_line)}</div>'
    )
