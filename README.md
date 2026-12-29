# 🗑️ Harmonogram Wywozu Odpadów (ICS) dla Domoticz

Wtyczka (plugin) w języku Python dla systemu inteligentnego domu **Domoticz** (kompatybilna również z **ImperiHome**), która automatycznie pobiera terminy odbioru odpadów z kalendarzy `.ics`, wyświetla je na czytelnym kafelku oraz wysyła poranne przypomnienia o wystawieniu pojemników.

---

## ✨ Główne funkcjonalności

* **Obsługa dwóch harmonogramów jednocześnie:** Możliwość podpięcia jednego lub dwóch niezależnych źródeł `.ics` (np. osobny plik dla odpadów komunalnych i osobny dla BIO/gabarytów) – zarówno z dysku lokalnego, jak i bezpośrednio z linku URL (`http`/`https`).
* **Podgląd 2 w 1 na kafelku (`Terminy`):**
  * **Najbliższy wywóz (DUŻE LITERY):** Data, dzień tygodnia, odliczanie dni (`🚨 DZISIAJ DO 7:00`, `⚠️ JUTRO WYSTAW`, `⏳ ZA X DNI`) oraz frakcje odpadów.
  * **Kolejny wywóz (małe litery):** Zapowiedź następnego terminu w kalendarzu.
* **Automatyczne przełączanie o 12:00 (Auto-Rollover):** W dniu odbioru, po godzinie 12:00 w południe, kafelek automatycznie ukrywa dzisiejszy termin i pokazuje kolejny wywóz.
* **Inteligentne powiadomienia poranne:** W dniu odbioru o ustawionej godzinie (domyślnie `06:15`) wysyła powiadomienie przez system Domoticza. Powiadomienia działają wyłącznie **do godziny 12:00**, dzięki czemu ewentualny popołudniowy restart wtyczki nie generuje zbędnych alertów.
* **Kolorowe oznaczenia frakcji (Emoji):**
  * 🔵 Papier • 🟢 Szkło • 🟡 Plastik (*Segregowane*)
  * ⚫ Zmieszane
  * 🟤 Biodegradowalne (*Bio*)
  * 🟣 Wielkogabarytowe (*Gabaryty*)
  * 🗑️ Inne niestandardowe frakcje z kalendarza.
* **Elastyczny format daty:** Możliwość wyboru formatu `DD.MM.RRRR`, `DD.MM` lub `RRRR-MM-DD`.

---

## 🚀 Instalacja (przez `git clone` prosto do Domoticza)

1. Zaloguj się przez SSH na swój serwer z Domoticzem (np. Raspberry Pi) i przejdź do katalogu wtyczek:
   ```bash
   cd ~/domoticz/plugins
   ```

2. Sklonuj swoje repozytorium GitHub (podmień adres URL na własny):
   ```bash
   git clone https://github.com/TWOJ_LOGIN/harmonogram-odpadow-ics.git
   ```

3. Nadaj uprawnienia wykonywania plikowi `plugin.py`:
   ```bash
   chmod +x harmonogram-odpadow-ics/plugin.py
   ```

4. Zrestartuj usługę Domoticz:
   ```bash
   sudo systemctl restart domoticz.service
   ```

### 🔄 Aktualizacja wtyczki w przyszłości
Aby pobrać najnowszą wersję z GitHuba:
```bash
cd ~/domoticz/plugins/harmonogram-odpadow-ics
git pull
sudo systemctl restart domoticz.service
```

---

## ⚙️ Konfiguracja w panelu Domoticz

1. Otwórz panel Domoticz i przejdź do **Konfiguracja -> Sprzęt** (*Setup -> Hardware*).
2. Z listy rozwijanej **Typ** (*Type*) wybierz **`Harmonogram Odpadów (ICS) dla Domoticz`**.
3. Uzupełnij parametry:
   * **Harmonogram #1:** Ścieżka do pliku lokalnego (np. `/home/pi/domoticz/plugins/harmonogram-odpadow-ics/2026.ics`) lub link URL (`https://...`).
   * **Harmonogram #2:** *(Opcjonalnie)* Drugi plik lub link ICS.
   * **Format daty:** Wybierz preferowany zapis daty (`DD.MM.RRRR`, `DD.MM` lub `RRRR-MM-DD`).
   * **Powiadomienia w dniu wywozu:** `Włączone` lub `Wyłączone`.
   * **Godzina powiadomienia (GG:MM):** Godzina porannego przypomnienia (domyślnie `06:15`).
   * **Debug:** `False` (lub `True` do diagnostyki w logach).
4. Kliknij **Dodaj** (*Add*). W zakładce **Urządzenia** (*Devices*) pojawi się nowe urządzenie tekstowe o nazwie **`Terminy`** – aktywuj je zieloną strzałką.

---

## 📝 Licencja

Projekt udostępniany na licencji MIT. Autor: **DjPiotrus** (Modyfikacje 2026).
