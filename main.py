import asyncio
import aiohttp
from utils import utils
import json
import resend
import os
from dotenv import load_dotenv
import time

load_dotenv()
resend.api_key = os.environ.get("RESEND_API_KEY")

async def fetch():
    async with aiohttp.ClientSession() as session:
        async with session.get(url=utils.SHOWTIMES_ENDPOINT, headers=utils.HEADERS, params=utils.PARAMS) as response:
            if response.status == 200:
                return await response.json()
            else:
                print(response)
                return None

def fmt_time(time_raw):
    try:
        from datetime import datetime
        t_str = time_raw[11:16] if "T" in time_raw else time_raw
        return datetime.strptime(t_str, "%H:%M").strftime("%-I:%M %p")
    except Exception:
        return time_raw

def fmt_date(date_raw):
    try:
        from datetime import datetime
        return datetime.fromisoformat(date_raw).strftime("%B %-d, %Y")
    except Exception:
        return date_raw

def fmt_runtime(minutes):
    try:
        m = int(minutes)
        return f"{m // 60}h {m % 60}m"
    except Exception:
        return str(minutes)

def seat_style(seats, sold_out):
    if sold_out:
        return "#dc2626", "#fef2f2", "Sold Out"
    if isinstance(seats, int) and seats < 100:
        return "#d97706", "#fffbeb", f"{seats} left"
    return "#16a34a", "#f0fdf4", f"{seats} left"

def build_html(data):
    dates  = data.get('dates', [{}])
    movies = dates[0].get('movies', []) if dates else []
    movie  = movies[0] if movies else {}

    film_name  = movie.get('name', 'Unknown Film')
    theatre    = data.get('theatre', 'Unknown Theatre')
    date_label = fmt_date(dates[0].get('startDate', ''))
    runtime    = fmt_runtime(movie.get('runtimeInMinutes', '—'))
    rating     = movie.get('localRating', '—')
    warnings   = ", ".join(movie.get('warnings', []))
    page       = movie.get('detailPageUrl', '#')

    exp_blocks = ""
    for experience in movie.get('experiences', []):
        exp_type = ", ".join(experience.get('experienceTypes', []))
        session_rows = ""

        for session in experience.get('sessions', []):
            time_label = fmt_time(session.get('showStartDateTime', ''))
            auditorium = session.get('auditorium', '—')
            seats      = session.get('seatsRemaining', '—')
            sold_out   = session.get('isSoldOut', False)
            ticket_url = session.get('ticketingUrl', '#')
            fg, bg, seat_label = seat_style(seats, sold_out)

            session_rows += f"""
<tr>
  <td style="padding:0 0 8px 0;">
    <table width="100%" cellpadding="0" cellspacing="0" style="background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;table-layout:fixed;">
      <tr>
        <td width="80" style="padding:11px 0 11px 14px;vertical-align:middle;">
          <span style="font-size:15px;font-weight:800;color:#1e293b;font-family:Arial,sans-serif;white-space:nowrap;">{time_label}</span>
        </td>
        <td style="padding:11px 4px;vertical-align:middle;overflow:hidden;">
          <span style="font-size:12px;color:#64748b;font-family:Arial,sans-serif;white-space:nowrap;">{auditorium}</span>
        </td>
        <td width="82" style="padding:11px 4px;vertical-align:middle;text-align:center;">
          <span style="display:inline-block;background:{bg};color:{fg};border:1px solid {fg};border-radius:20px;padding:3px 8px;font-size:11px;font-weight:700;font-family:Arial,sans-serif;white-space:nowrap;">{seat_label}</span>
        </td>
        <td width="52" style="padding:11px 10px 11px 4px;vertical-align:middle;text-align:center;">
          <a href="{ticket_url}" style="display:inline-block;background:#6366f1;color:#ffffff;text-decoration:none;border-radius:7px;padding:6px 10px;font-size:12px;font-weight:700;font-family:Arial,sans-serif;white-space:nowrap;">Book</a>
        </td>
      </tr>
    </table>
  </td>
</tr>"""

        exp_blocks += f"""
<tr>
  <td style="padding:6px 0 8px 0;">
    <span style="display:inline-block;background:#ede9fe;color:#7c3aed;border-radius:20px;padding:4px 12px;font-size:11px;font-weight:700;font-family:Arial,sans-serif;letter-spacing:.06em;text-transform:uppercase;">{exp_type}</span>
  </td>
</tr>
{session_rows}
<tr><td style="height:6px;"></td></tr>"""

    warn_badge = ""
    if warnings:
        warn_badge = f'<td style="padding-right:6px;padding-bottom:6px;"><span style="display:inline-block;background:#fef2f2;color:#dc2626;border:1px solid #fecaca;border-radius:20px;padding:5px 10px;font-size:11px;font-weight:600;font-family:Arial,sans-serif;">&#9888; {warnings}</span></td>'

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1">
<title>Cineplex Showtimes</title>
</head>
<body style="margin:0;padding:0;background:#f1f5f9;-webkit-text-size-adjust:100%;">

<table width="100%" cellpadding="0" cellspacing="0" style="background:#f1f5f9;padding:16px 10px;">
<tr><td align="center">

  <table width="100%" cellpadding="0" cellspacing="0" style="max-width:460px;background:#ffffff;border-radius:16px;overflow:hidden;box-shadow:0 2px 16px rgba(0,0,0,.10);">

    <!-- HEADER -->
    <tr>
      <td style="background:linear-gradient(135deg,#4f46e5 0%,#7c3aed 100%);padding:20px 18px 16px;">
        <p style="margin:0 0 5px 0;font-size:10px;color:#c4b5fd;font-weight:700;letter-spacing:.12em;text-transform:uppercase;font-family:Arial,sans-serif;">CINEPLEX SHOWTIMES</p>
        <p style="margin:0 0 10px 0;font-size:19px;font-weight:800;color:#ffffff;line-height:1.25;font-family:Arial,sans-serif;">{film_name}</p>
        <p style="margin:0 0 3px 0;font-size:12px;color:#ddd6fe;font-family:Arial,sans-serif;">&#128205; {theatre}</p>
        <p style="margin:0;font-size:12px;color:#ddd6fe;font-family:Arial,sans-serif;">&#128197; {date_label}</p>
      </td>
    </tr>

    <!-- META BADGES -->
    <tr>
      <td style="padding:12px 18px 10px;border-bottom:1px solid #f1f5f9;">
        <table cellpadding="0" cellspacing="0"><tr>
          <td style="padding-right:6px;padding-bottom:4px;">
            <span style="display:inline-block;background:#f1f5f9;color:#475569;border-radius:20px;padding:5px 10px;font-size:11px;font-weight:600;font-family:Arial,sans-serif;">&#9200; {runtime}</span>
          </td>
          <td style="padding-right:6px;padding-bottom:4px;">
            <span style="display:inline-block;background:#f1f5f9;color:#475569;border-radius:20px;padding:5px 10px;font-size:11px;font-weight:600;font-family:Arial,sans-serif;">&#127380; {rating}</span>
          </td>
          {warn_badge}
        </tr></table>
      </td>
    </tr>

    <!-- SHOWTIMES -->
    <tr>
      <td style="padding:12px 18px 14px;">
        <table width="100%" cellpadding="0" cellspacing="0">
          {exp_blocks}
        </table>
      </td>
    </tr>

    <!-- FOOTER -->
    <tr>
      <td style="background:#f8fafc;border-top:1px solid #e2e8f0;padding:11px 18px;text-align:center;">
        <a href="{page}" style="color:#6366f1;font-size:12px;font-weight:700;text-decoration:none;font-family:Arial,sans-serif;">View on Cineplex &#8594;</a>
        <p style="margin:5px 0 0;font-size:10px;color:#94a3b8;font-family:Arial,sans-serif;">Cineplex Bot &middot; Sahil Kharoud</p>
      </td>
    </tr>

  </table>

</td></tr>
</table>

</body>
</html>"""
    return html

async def send_email(html):
    params: resend.Emails.SendParams = {
        "from": "Sahil Kharoud (Cineplex Bot) <skharoud@devscord.com>",
        "to": [],
        "subject": "Found Following Shows on Cineplex",
        "html": html
    }
    return resend.Emails.send(params)

async def main():
    while True:
        data = await fetch()
        if data:
            data = data[0]
            with open("dump.json", "w") as file:
                file.write(json.dumps(data, indent=4))
            try:
                html = build_html(data)
                await send_email(html)
                print("Email sent successfully.")
            except Exception as e:
                fallback_html = f"<pre style='font-size:11px;'>{json.dumps(data, indent=4)}</pre>"
                await send_email(fallback_html)
                raise e
            break
        else:
            time.sleep(90)
            continue

asyncio.run(main())