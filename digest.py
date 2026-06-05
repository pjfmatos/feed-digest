"""
digest.py — Agrega feeds RSS e envia digest diário por Gmail
Configuração: definir as variáveis de ambiente GMAIL_USER e GMAIL_APP_PASSWORD
"""

import os
import smtplib
import feedparser
from datetime import datetime, timezone, timedelta
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

# ── Configuração ────────────────────────────────────────────────────────────
GMAIL_USER     = os.environ["GMAIL_USER"]          # ex: meuemail@gmail.com
GMAIL_PASSWORD = os.environ["GMAIL_APP_PASSWORD"]  # App Password do Google
DESTINATARIOS  = os.environ.get("DIGEST_TO", GMAIL_USER).split(",")
PAGINA_WEB     = os.environ.get("PAGE_URL", "https://SEU-UTILIZADOR.github.io/feed-digest/")
HORAS_ATRAS    = int(os.environ.get("HORAS_ATRAS", "24"))

TEMAS = [
    {
        "nome": "🌡️ Alterações Climáticas",
        "cor": "#1a6b3c",
        "feeds": [
            ("Climate Home News",  "https://www.climatechangenews.com/feed/"),
            ("Carbon Brief",       "https://www.carbonbrief.org/feed"),
            ("APA Portugal",       "https://apambiente.pt/feed"),
        ],
    },
    {
        "nome": "🌿 Sustentabilidade",
        "cor": "#2d6a4f",
        "feeds": [
            ("GreenSavers PT",     "https://greensavers.sapo.pt/feed/"),
            ("UNEP",               "https://www.unep.org/rss.xml"),
            ("SDG Monitor",        "https://sdg.iisd.org/feed/"),
        ],
    },
    {
        "nome": "🏫 Escolas Portugal",
        "cor": "#7f4f24",
        "feeds": [
            ("Público Educação",   "https://feeds.feedburner.com/PublicoEducacao"),
            ("Educare.pt",         "https://www.educare.pt/rss/noticias/"),
            ("TSF Sociedade",      "https://www.tsf.pt/RSS/Sociedade.xml"),
        ],
    },
    {
        "nome": "📍 Alentejo",
        "cor": "#5c4033",
        "feeds": [
            ("Sul Informação",     "https://www.sulinformacao.pt/feed/"),
            ("Jornal do Alentejo", "https://www.jornaldoalentejo.pt/feed/"),
            ("Rádio Portalegre",   "https://radiopordelagre.pt/feed/"),
        ],
    },
    {
        "nome": "📄 Papers & Investigação",
        "cor": "#1d3557",
        "feeds": [
            ("arXiv Env. Science", "https://export.arxiv.org/rss/physics.ao-ph"),
            ("ERIC Education",     "https://eric.ed.gov/rss/recent.xml"),
        ],
    },
]

# ── Funções ──────────────────────────────────────────────────────────────────

def fetch_items(feeds, horas_atras):
    limite = datetime.now(timezone.utc) - timedelta(hours=horas_atras)
    items = []
    for nome, url in feeds:
        try:
            parsed = feedparser.parse(url)
            for entry in parsed.entries[:15]:
                pub = None
                if hasattr(entry, "published_parsed") and entry.published_parsed:
                    pub = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
                elif hasattr(entry, "updated_parsed") and entry.updated_parsed:
                    pub = datetime(*entry.updated_parsed[:6], tzinfo=timezone.utc)
                if pub and pub < limite:
                    continue
                title = getattr(entry, "title", "Sem título")
                link  = getattr(entry, "link", "#")
                desc  = getattr(entry, "summary", "")
                # limpar html da descrição
                import re
                desc = re.sub(r"<[^>]+>", "", desc).strip()[:200]
                items.append({
                    "source": nome,
                    "title":  title,
                    "link":   link,
                    "desc":   desc,
                    "pub":    pub,
                })
        except Exception as e:
            print(f"  [aviso] {nome}: {e}")
    items.sort(key=lambda x: x["pub"] or datetime.min.replace(tzinfo=timezone.utc), reverse=True)
    return items[:20]


def render_tema_html(tema, items):
    if not items:
        return ""
    cards = ""
    for it in items:
        data = it["pub"].strftime("%d %b %Y") if it["pub"] else ""
        cards += f"""
        <tr><td style="padding:0 0 14px 0;">
          <table width="100%" cellpadding="0" cellspacing="0">
            <tr><td>
              <p style="margin:0 0 2px; font-size:10px; font-weight:700; letter-spacing:.08em;
                         text-transform:uppercase; color:{tema['cor']};">{it['source']}</p>
              <a href="{it['link']}" style="font-family:'Georgia',serif; font-size:15px;
                 color:#1a1a1a; text-decoration:none; line-height:1.4;
                 display:block; margin-bottom:3px;">{it['title']}</a>
              <p style="margin:0; font-size:12px; color:#777;">{it['desc'][:160] + ('…' if len(it['desc'])>160 else '')}</p>
              <p style="margin:4px 0 0; font-size:11px; color:#bbb;">{data}</p>
            </td></tr>
          </table>
        </td></tr>"""

    return f"""
    <table width="100%" cellpadding="0" cellspacing="0" style="margin-bottom:28px;">
      <tr><td style="padding:0 0 10px 0; border-bottom:2px solid {tema['cor']}; margin-bottom:12px;">
        <h2 style="margin:0; font-family:'Georgia',serif; font-size:18px;
                   color:{tema['cor']};">{tema['nome']}</h2>
      </td></tr>
      <tr><td style="padding-top:12px;">
        <table width="100%" cellpadding="0" cellspacing="0">
          {cards}
        </table>
      </td></tr>
    </table>"""


def build_email_html(temas_com_items, data_str, pagina_url):
    corpo = "".join(render_tema_html(t, items) for t, items in temas_com_items if items)
    total = sum(len(items) for _, items in temas_com_items)

    if total == 0:
        corpo = "<p style='color:#888;text-align:center;padding:2rem;'>Sem novidades nas últimas 24 horas.</p>"

    return f"""<!DOCTYPE html>
<html lang="pt"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
</head>
<body style="margin:0;padding:0;background:#f5f1ea;font-family:'Helvetica Neue',Arial,sans-serif;">
<table width="100%" cellpadding="0" cellspacing="0">
<tr><td align="center" style="padding:32px 16px;">
<table width="600" cellpadding="0" cellspacing="0"
       style="background:#fdfcf9;border-radius:8px;overflow:hidden;
              box-shadow:0 2px 12px rgba(0,0,0,.08);">

  <!-- Cabeçalho -->
  <tr><td style="background:#2d6a4f;padding:28px 32px;">
    <p style="margin:0 0 4px;font-size:10px;font-weight:700;letter-spacing:.12em;
               text-transform:uppercase;color:rgba(255,255,255,.6);">Observatório · Alto Alentejo</p>
    <h1 style="margin:0 0 6px;font-family:'Georgia',serif;font-size:24px;
               color:#fff;font-weight:400;">Digest Diário</h1>
    <p style="margin:0;font-size:13px;color:rgba(255,255,255,.7);">{data_str} · {total} artigos novos</p>
  </td></tr>

  <!-- Corpo -->
  <tr><td style="padding:28px 32px;">
    {corpo}
    <table width="100%" cellpadding="0" cellspacing="0" style="margin-top:8px;">
      <tr><td align="center">
        <a href="{pagina_url}"
           style="display:inline-block;background:#2d6a4f;color:#fff;
                  text-decoration:none;padding:11px 28px;border-radius:6px;
                  font-size:13px;font-weight:600;">Ver página completa →</a>
      </td></tr>
    </table>
  </td></tr>

  <!-- Rodapé -->
  <tr><td style="padding:16px 32px;border-top:1px solid #e8e4dc;
                  text-align:center;font-size:11px;color:#bbb;">
    Observatório de Feeds · Educação, Ambiente &amp; Alentejo<br>
    Enviado automaticamente por GitHub Actions
  </td></tr>

</table>
</td></tr>
</table>
</body></html>"""


def send_email(html_body, data_str, destinatarios):
    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"[Observatório] Digest {data_str}"
    msg["From"]    = GMAIL_USER
    msg["To"]      = ", ".join(destinatarios)
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(GMAIL_USER, GMAIL_PASSWORD)
        smtp.sendmail(GMAIL_USER, destinatarios, msg.as_string())
    print(f"✅ Digest enviado para {', '.join(destinatarios)}")


# ── Main ─────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    data_str = datetime.now().strftime("%A, %d de %B de %Y")
    print(f"🔄 A agregar feeds — {data_str}")

    temas_com_items = []
    for tema in TEMAS:
        print(f"  {tema['nome']}…")
        items = fetch_items(tema["feeds"], HORAS_ATRAS)
        temas_com_items.append((tema, items))
        print(f"    {len(items)} artigos encontrados")

    html = build_email_html(temas_com_items, data_str, PAGINA_WEB)
    send_email(html, data_str, DESTINATARIOS)
