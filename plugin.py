# -*- coding: utf-8 -*-
# ==============================================================================
#  Harmonogram Wywozu Odpadów (ICS) - Python Plugin dla Domoticz
#  Autor: DjPiotrus (Modyfikacje 2026)
#  Wersja: 9.8
# ==============================================================================
"""
<plugin key="harmonogram-odpadow-ics" name="Harmonogram Odpadów (ICS) dla Domoticz" author="DjPiotrus" version="7.8">
    <description>
        <h2>🗑️ Harmonogram Wywozu Odpadów (ICS) dla Domoticz</h2>
        <p><b>Autor:</b> DjPiotrus | <b>Wersja wtyczki:</b> 9.8</p>
        <hr/>
        <h3>✨ Co robi ta wtyczka?</h3>
        <p>Wtyczka automatycznie pobiera terminy odbioru śmieci z kalendarzy w formacie <b>.ics</b> (lokalnych lub online) i prezentuje je na czytelnym kafelku tekstowym <i>"Terminy"</i> z kolorowymi ikonami frakcji.</p>

        <h3>🚀 Główne funkcjonalności:</h3>
        <ul>
            <li><b>Obsługa dwóch harmonogramów jednocześnie:</b> możliwość połączenia dwóch różnych plików lub linków ICS (np. osobny kalendarz dla odpadów zmieszanych/segregowanych oraz osobny dla BIO lub gabarytów).</li>
            <li><b>Podgląd bieżącego i kolejnego wywozu:</b> główna sekcja kafelka wyraźnie pokazuje najbliższy odbiór (DUŻYMI LITERAMI) wraz z odliczaniem dni (<i>DZISIAJ DO 7:00</i>, <i>JUTRO WYSTAW</i>, <i>ZA X DNI</i>), a sekcja dolna zapowiada kolejny termin (małymi literami).</li>
            <li><b>Automatyczne przełączanie o 12:00 (Auto-Rollover):</b> w dniu wywozu, po godzinie 12:00 w południe, kafelek automatycznie ukrywa dzisiejszy (zakończony) odbiór i przełącza widok na następny zaplanowany termin.</li>
            <li><b>Inteligentne powiadomienia poranne:</b> w dniu wywozu, o wybranej godzinie (domyślnie 06:15), Domoticz wysyła alert z listą pojemników do wystawienia. Powiadomienia są aktywne wyłącznie do godziny 12:00 (nie dublują się po południu, np. po restarcie systemu).</li>
            <li><b>Kolorowe oznaczenia frakcji (Emoji):</b> automatyczne rozpoznawanie i oznaczanie odpadów:
                <br/>🔵 Papier • 🟢 Szkło • 🟡 Plastik (Segregowane) | ⚫ Zmieszane | 🟤 Biodegradowalne | 🟣 Wielkogabarytowe
            </li>
            <li><b>Własny format daty:</b> wybór sposobu wyświetlania dat (DD.MM.RRRR, DD.MM lub RRRR-MM-DD).</li>
        </ul>

        <h3>⚙️ Instrukcja konfiguracji:</h3>
        <p>W polu <b>Harmonogram #1</b> (oraz opcjonalnie <b>#2</b>) podaj pełną ścieżkę do pliku lokalnego na dysku (np. <code>/home/pi/domoticz/plugins/2026.ics</code>) lub bezpośredni adres URL (<code>http://...</code> / <code>https://...</code>).</p>
    </description>
    <params>
        <param field="Mode1" label="Harmonogram #1" width="350px" required="true" default=""/>
        <param field="Mode2" label="Harmonogram #2" width="350px" required="false" default=""/>
        <param field="Mode3" label="Format daty" width="200px">
            <options>
                <option label="DD.MM.RRRR" value="%d.%m.%Y" default="True"/>
                <option label="DD.MM" value="%d.%m"/>
                <option label="RRRR-MM-DD" value="%Y-%m-%d"/>
            </options>
        </param>
        <param field="Mode4" label="Powiadomienia w dniu wywozu" width="150px">
            <options>
                <option label="Włączone" value="True" default="True"/>
                <option label="Wyłączone" value="False"/>
            </options>
        </param>
        <param field="Mode5" label="Godzina powiadomienia (GG:MM)" width="100px" required="false" default="06:15"/>
        <param field="Mode6" label="Debug" width="75px">
            <options>
                <option label="True" value="Debug"/>
                <option label="False" value="Normal" default="True"/>
            </options>
        </param>
    </params>
</plugin>
"""

import Domoticz
import datetime
import urllib.request
import re
import traceback

DNI_TYGODNIA = [
    "PONIEDZIAŁEK", "WTOREK", "ŚRODA", "CZWARTEK", "PIĄTEK", "SOBOTA", "NIEDZIELA"
]

def load_ics_content(source):
    source = source.strip()
    if source.startswith(("http://", "https://")):
        req = urllib.request.Request(source, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=5) as response:
            return response.read().decode('utf-8')
    else:
        with open(source, 'r', encoding='utf-8') as f:
            return f.read()

def parse_ics_events(content):
    content = re.sub(r'\r?\n[ \t]', '', content)
    events = set()
    vevents = re.findall(r'BEGIN:VEVENT(.*?)END:VEVENT', content, re.DOTALL)
    for block in vevents:
        dt_match = re.search(r'DTSTART(?:;[^:\r\n]+)?:(\d{8})', block)
        sum_match = re.search(r'SUMMARY:([^\r\n]+)', block)
        if dt_match and sum_match:
            date_str = dt_match.group(1)
            ev_date = datetime.datetime.strptime(date_str, "%Y%m%d").date()
            summary = sum_match.group(1).replace("\\,", ",").strip()
            events.add((ev_date, summary))
    return list(events)

def get_all_events(sources):
    events = set()
    for src in sources:
        if not src:
            continue
        try:
            content = load_ics_content(src)
            events.update(parse_ics_events(content))
        except Exception as e:
            Domoticz.Error("Błąd wczytywania pliku ICS ({}): {}".format(src, str(e)))
    return list(events)

def format_fraction_emoji(name):
    n = name.upper()
    if "SEGREGOWANE" in n:
        return "🔵 PAPIER • 🟢 SZKŁO • 🟡 PLASTIK"
    elif "ZMIESZANE" in n:
        return "⚫ ZMIESZANE"
    elif "BIO" in n:
        return "🟤 BIODEGRADOWALNE"
    elif "GABARYT" in n:
        return "🟣 WIELKOGABARYTOWE"
    else:
        return "🗑️ {}".format(name)

class BasePlugin:

    def __init__(self):
        self.heartbeat_counter = 0
        self.last_update_date = None
        self.last_after_noon = None
        self.last_notified_date = None

    def onStart(self):
        try:
            Domoticz.Heartbeat(30)
            if Parameters.get("Mode6", "Normal") != "Normal":
                Domoticz.Debugging(1)
            if 1 not in Devices:
                Domoticz.Device(Name="Terminy", Unit=1, TypeName="Text", Used=1).Create()
            self.update_schedules()
        except Exception:
            Domoticz.Error("Wyjątek w onStart:\n" + traceback.format_exc())
        return True

    def onCommand(self, Unit, Command, Level, Color):
        return True

    def onConnect(self, Connection, Status, Description):
        return True

    def onMessage(self, Connection, Data):
        return True

    def onDisconnect(self, Connection):
        return True

    def onHeartbeat(self):
        try:
            self.heartbeat_counter += 1
            now = datetime.datetime.now()
            today = now.date()
            is_after_noon = (now.hour >= 12)

            if today != self.last_update_date or is_after_noon != self.last_after_noon or self.heartbeat_counter >= 120:
                self.heartbeat_counter = 0
                self.update_schedules()

            self.check_and_send_notification(now)
        except Exception:
            Domoticz.Error("Wyjątek w onHeartbeat:\n" + traceback.format_exc())
        return True

    def check_and_send_notification(self, now):
        if Parameters.get("Mode4", "False") != "True":
            return

        if now.hour >= 12:
            return

        today = now.date()
        if self.last_notified_date == today:
            return

        time_str = Parameters.get("Mode5", "06:15").strip()
        try:
            parts = time_str.split(":")
            target_hour = int(parts[0])
            target_minute = int(parts[1]) if len(parts) > 1 else 0
        except Exception:
            Domoticz.Error("Nieprawidłowy format godziny powiadomienia: '{}' (użyj GG:MM, np. 06:15)".format(time_str))
            return

        if (now.hour > target_hour) or (now.hour == target_hour and now.minute >= target_minute):
            sources = [Parameters.get("Mode1", ""), Parameters.get("Mode2", "")]
            all_events = get_all_events(sources)

            today_fractions = sorted([
                format_fraction_emoji(s.replace("Wywóz odpadów: ", "").strip().upper())
                for d, s in all_events if d == today
            ])

            if today_fractions:
                subject = "🚨 Wywóz odpadów DZISIAJ"
                body = "Dzisiaj odbiór: {}. Wystaw pojemniki przed 7:00!".format(", ".join(today_fractions))
                Domoticz.SendNotification(subject, body)
                Domoticz.Log("Wysłano powiadomienie: " + body)
                self.last_notified_date = today

    def update_schedules(self):
        sources = [Parameters.get("Mode1", ""), Parameters.get("Mode2", "")]
        all_events = get_all_events(sources)
        if not all_events:
            return

        now = datetime.datetime.now()
        today_date = now.date()
        is_after_noon = (now.hour >= 12)

        self.last_update_date = today_date
        self.last_after_noon = is_after_noon

        min_date = (today_date + datetime.timedelta(days=1)) if is_after_noon else today_date

        upcoming = sorted(
            [(d, s.replace("Wywóz odpadów: ", "").strip().upper()) for d, s in all_events if d >= min_date],
            key=lambda x: x[0]
        )

        if not upcoming:
            plain_text = "BRAK DANYCH W KALENDARZU"
        else:
            next_date = upcoming[0][0]
            days_left = (next_date - today_date).days
            day_name = DNI_TYGODNIA[next_date.weekday()]
            date_fmt = Parameters.get("Mode3", "%d.%m.%Y") or "%d.%m.%Y"
            fractions = sorted([name for d, name in upcoming if d == next_date])

            if days_left == 0:
                status_line = "🚨 DZISIAJ DO 7:00"
            elif days_left == 1:
                status_line = "⚠️ JUTRO WYSTAW"
            else:
                status_line = "⏳ ZA {} DNI".format(days_left)

            date_header = "📅 {} ({})".format(next_date.strftime(date_fmt), day_name)
            emoji_fractions = [format_fraction_emoji(f) for f in fractions]
            
            plain_text = "{}\n{}\n──────────────\n{}".format(
                date_header, status_line, "\n".join(emoji_fractions)
            )

            further_upcoming = [item for item in upcoming if item[0] > next_date]
            if further_upcoming:
                second_date = further_upcoming[0][0]
                second_day_name = DNI_TYGODNIA[second_date.weekday()].lower()
                second_fractions = sorted([name for d, name in further_upcoming if d == second_date])
                second_emoji_fractions = [format_fraction_emoji(f).lower() for f in second_fractions]

                plain_text += "\n──────────────\nkolejny: {} ({})\n{}".format(
                    second_date.strftime(date_fmt),
                    second_day_name,
                    "\n".join(second_emoji_fractions)
                )

        Domoticz.Debug("Nowy tekst kafelka:\n" + plain_text)
        if 1 in Devices and Devices[1].sValue != plain_text:
            Devices[1].Update(0, plain_text)

    def onStop(self):
        return True

global _plugin
_plugin = BasePlugin()

def onStart():
    global _plugin
    _plugin.onStart()

def onStop():
    global _plugin
    _plugin.onStop()

def onConnect(Connection, Status, Description):
    global _plugin
    _plugin.onConnect(Connection, Status, Description)

def onMessage(Connection, Data):
    global _plugin
    _plugin.onMessage(Connection, Data)

def onDisconnect(Connection):
    global _plugin
    _plugin.onDisconnect(Connection)

def onCommand(Unit, Command, Level, Color):
    global _plugin
    _plugin.onCommand(Unit, Command, Level, Color)

def onHeartbeat():
    global _plugin
    _plugin.onHeartbeat()
