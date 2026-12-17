[English](README.md) | **Deutsch**

# D132 Car Programmer

*für Carrera® Digital 132 und 124*

Ein kleines Gerät mit Batterie, das Carrera-Digital-132/124-Autos **neben der Bahn** programmiert: Gerät auf
das umgedrehte Auto legen (Leitkiel im Slot), **Regler (1–6), Speed (0–15) und Bremse (0–15)** wählen und
„Schreiben“ drücken. Die große Bahn läuft weiter, kein anderes Auto muss herunter.

<p align="center">
  <img src="photos/demo.gif" alt="Ein Auto programmieren: Gerät auf das umgedrehte Auto legen und lang drücken" width="480">
</p>
<p align="center"><a href="photos/demo.mp4">Ganzes Video (40 s)</a></p>
<p align="center"><a href="https://ko-fi.com/tenvain"><img src="https://img.shields.io/badge/Ko--fi-Buy%20me%20a%20coffee-FF5E5B?logo=ko-fi&logoColor=white" alt="Unterstütze mich auf Ko-fi"></a></p>

<p align="center">
  <img src="photos/01-programmer-on-car.jpg" alt="Der Programmierer liegt auf der Unterseite eines Autos" width="360">
  <img src="photos/03-bottom-contacts.jpg" alt="Unterseite des Gehäuses: Slot für den Leitkiel und zwei Kupferkontakte" width="360">
</p>

> **Status:** Der Prototyp mit Wemos S2 Mini funktioniert. **Erfolgreich getestet** mit dem originalen
> Carrera-Digital-132-Decoder und dem D132-Decoder MPL QX2021 von [MyPaceLoft](https://www.mypaceloft.de/de/).
> **Noch nicht getestet:** 1:24-Autos (D124) und andere Decoder. Hilfe beim Testen ist sehr willkommen, siehe
> [Hilfe gesucht: Tests](#hilfe-gesucht-tests).

Die ausführliche Hardware-, Bau- und Gehäuse-Dokumentation gibt es auf Englisch, mit vielen Tabellen und Bildern.

## Schnellstart
Grob **20–30 € an Bauteilen** und **ein Abend Löten**, dazu die Druckzeit für das Gehäuse.

1. **Teile kaufen:** Wemos S2 Mini, Wandler-Module MT3608 und Mini-360, 0,96"-OLED, Drehgeber EC11, IRLZ44N
   und ein paar Kleinteile. Vollständige Liste: [hardware/README.md](hardware/README.md#parts-list).
2. **Gehäuse drucken:** STL-Dateien und Schrauben in [case/](case/).
3. **Lochrasterplatine löten:** Schritt für Schritt in den [Bauschritten](hardware/perfboard-s2mini-build.md).
   Die Wandler vor dem Anschließen auf 5,0 V und 16 V einstellen.
4. **Firmware flashen,** direkt im Browser ohne Installation: siehe
   [Firmware flashen](#firmware-flashen-ohne-selbst-zu-bauen).

## Was es kann und was nicht
- Schreibt immer alle drei Werte: Reglernummer, Speed, Bremse.
- **Auslesen geht nicht.** Der Decoder im Auto hat keinen Rückkanal (auch die Control Unit zeigt nur ihre eigenen
  gespeicherten Werte). Nach dem Einschalten zeigt das Gerät **Regler 1, Speed 8, Bremse 8**. Im Betrieb bleiben
  die zuletzt eingestellten Werte stehen, gespeichert wird nichts.
- **Carrera Digital 143 wird nicht unterstützt.** D143-Decoder lassen sich nicht mit Speed und Bremse programmieren.
- Tank-, Ghostcar- und Pacecar-Modus werden nicht eingestellt.

## Bedienung
Ein einziger Bildschirm mit drei großen Zahlen: **Regler · Speed · Bremse**. Das aktive Feld ist hell hinterlegt.

<p align="center">
  <img src="photos/02-main-screen.jpg" alt="Hauptbildschirm mit Regler, Speed und Bremse" width="300">
</p>

| Aktion | Wirkung |
|---|---|
| Drehen | Wert im aktiven Feld ändern |
| Klick | nächstes Feld (Regler → Speed → Bremse → Regler) |
| Lang drücken | alle drei Werte schreiben (ca. 5 s), danach „Fertig“ für 3 s |
| Lang drücken beim Schreiben | Abbruch |
| Schiebeschalter | Ein / Aus (das Gerät schläft nie, nach Gebrauch ausschalten) |

### Startbild und Einstellungen
Nach dem Einschalten zeigt das Gerät 2,5 s ein Startbild: Name und Firmware-Version, dazu fährt ein Slotcar
durchs Bild. **Klick oder Drehen**
überspringt es.

<p align="center">
  <img src="photos/04-splash-screen.jpg" alt="Startbild mit Name und Firmware-Version" width="260">
  <img src="photos/05-settings-menu.jpg" alt="Einstellungsmenü" width="260">
</p>

**Lang drücken auf dem Startbild** (oder die Taste schon beim Einschalten gedrückt halten) öffnet die
Einstellungen. Drehen wählt die Zeile, Klick ändert den Wert, die Änderung wirkt sofort:

| Einstellung | Werte |
|---|---|
| Sprache | Deutsch, English, Français, Italiano, Español, Nederlands (Standard: Deutsch) |
| Drehrichtung | normal / umgekehrt |
| Display | normal / um 180° gedreht |

„Speichern“ (oder lang drücken) speichert dauerhaft und geht zum Hauptbildschirm. Gespeichert werden nur diese
Einstellungen, nicht Regler, Speed und Bremse.

## Hardware
Wemos S2 Mini, Step-up MT3608, Step-down Mini-360, 0,96"-OLED, Drehgeber EC11, IRLZ44N und ein paar bedrahtete
Bauteile auf einer Lochrasterplatine mit 18 × 25 Löchern, versorgt von einem 9-V-Block. Schaltplan, Stückliste,
Lochraster-Layout und Bauschritte: [hardware/README.md](hardware/README.md). Das 3D-gedruckte Gehäuse:
[case/](case/).

## Firmware flashen (ohne selbst zu bauen)
Jedes Release auf GitHub enthält die fertige Firmware:

- **Web-Flasher:** Die Release-Notizen verlinken eine Seite, die den S2 Mini direkt aus dem Browser flasht
  (Chrome oder Edge am Computer, nichts zu installieren).
- **Download:** `d132-car-programmer-<version>.bin` aus dem neuesten Release, geflasht mit
  [esptool](https://github.com/espressif/esptool):
  ```bash
  esptool.py --chip esp32s2 write_flash 0x0 d132-car-programmer-<version>.bin
  ```

In beiden Fällen den S2 Mini vorher in den Download-Modus bringen: Taste `0` halten, kurz `RST` drücken, `0`
loslassen. Nach dem Flashen einmal `RST` drücken.

## Selbst bauen und flashen
Die Firmware wird mit [PlatformIO](https://platformio.org) gebaut:
```bash
pio run -t upload
```
Erstes Flashen des S2 Mini: Taste `0` halten, kurz `RST` drücken, `0` loslassen, dann hochladen.
```bash
pio device monitor
```
Host-Tests der Protokoll-Bibliothek:
```bash
pio test -e native
```

## Aufbau des Projekts
```
include/config.h                 Pins und Voreinstellungen
tools/git_version.py             Firmware-Version aus dem Git-Tag (v1.2 -> "1.2")
.github/workflows/build.yml      GitHub Actions: bauen und testen; ein Tag v* erstellt Release und Web-Flasher
web/                             Web-Flasher-Seite (ESP Web Tools), wird auf GitHub Pages veröffentlicht
lib/CarreraProtocol/             Datenworte, Manchester-Code, Zyklus, Programmierablauf (ohne Arduino)
src/track_driver.*               RMT + esp_timer: Datenstrom auf den Kontakten
src/hal.*                        Drehgeber und Taster
src/i18n.*                       alle Bildschirmtexte in sechs Sprachen
src/settings.*                   Einstellungen dauerhaft im Flash (NVS)
src/main.cpp                     Bedienung, Bildschirme, serielle Diagnose
test/test_protocol/              Unity-Tests (u. a. gegen Black-Box-Mitschnitte von slotbaer.de)
README.de.md                     diese deutsche Version (Standard: README.md auf Englisch)
CHANGELOG.md                     Änderungen je Version
LICENSE                          CC BY-NC-SA 4.0
.github/ISSUE_TEMPLATE/          Formular für Decoder-Testberichte
hardware/README.md               Schaltung, Pins, Stückliste, Inbetriebnahme
hardware/schematic-s2mini.svg    Schaltplan
hardware/perfboard-s2mini.*      Lochraster-Layout (Perfboard Designer), Bild und Bauschritte
hardware/tools/gen_schematic.py  erzeugt den Schaltplan (python3 hardware/tools/gen_schematic.py)
case/                            3D-gedrucktes Gehäuse: parametrisches Modell und STL-Dateien
```

## So funktioniert es
Das Gerät ist eine Mini-Control-Unit für ein einziges Auto: Es sendet den Carrera-Digital-Datenstrom
(Manchester-Code, 10 kBaud, alle 7,5 ms ein Wort) auf die Kontakte, mit Gas 0 und gesetztem
Programmiermodus-Bit. „Schreiben“ dauert ca. 5,3 s:

1. Kontakte an, der Decoder startet (525 ms).
2. Reglernummer, genau wie mit der CODE-Taste der CU: Die Weichentaste des Zielreglers wird zweimal „gedrückt“,
   die Kontakte gehen 525 ms auf 0 V (als würde man das Auto anheben), dann wird die Taste wieder zweimal
   „gedrückt“. Das Auto bestätigt mit einem kurzen Motor-Ruckler.
3. Speed und Bremse als Programmierworte (Befehl 0 und 1), jeweils zweimal gesendet wie bei der CU.
4. Das Reset-Wort `$10C3`, danach werden die Kontakte abgeschaltet.

Der Protokoll-Code liegt in `lib/CarreraProtocol/` und ist dort dokumentiert.

## Hilfe gesucht: Tests
Bisher wurde der Programmierer getestet mit:

| Decoder | Reglernummer | Speed | Bremse |
|---|---|---|---|
| Carrera Digital 132, originaler Decoder | ✅ | ✅ | ✅ |
| MPL QX2021 ([MyPaceLoft](https://www.mypaceloft.de/de/)) | ✅ | ✅ | ✅ |

Toll wäre es, wenn weitere Autos getestet würden, vor allem:
- **1:24-Autos (Carrera Digital 124).** Protokoll und Leitkiel sind gleich, es sollte also gehen. Kommen die
  Werte nicht an: RS auf 33 Ω verringern oder den MT3608 auf 18 V stellen (D124-Bahnen laufen mit 18 V).
- **Andere Decoder:** ältere oder neuere Carrera-Decoder-Versionen und Decoder anderer Hersteller, die auf
  Carrera-Digital-132/124-Bahnen laufen.

Bitte melde, was du ausprobiert hast, ob es geklappt hat oder nicht: auf GitHub ein Issue öffnen und
**„Decoder test report“** wählen. Das Formular fragt nach Auto und Decoder, welche Werte angekommen sind, der
Spannung des MT3608 und dem Wert von RS.

## Fehlersuche
Übernimmt ein Auto die Reglernummer nicht, `carrera::Timing` in `lib/CarreraProtocol/src/carrera_protocol.h`
anpassen: zuerst `pressesPerPhase = 1` probieren, dann die Druck- und Pausenzeiten verlängern.

## Unterstützen
Der Programmierer ist frei zum Nachbauen und Benutzen. Wenn er dir an der Bahn Zeit spart und du Danke sagen
möchtest, kannst du mir [auf Ko-fi einen Kaffee spendieren](https://ko-fi.com/tenvain). Testberichte,
Fehlermeldungen und Fotos von deinem Nachbau freuen mich genauso.

## Danksagungen
- Slotbär: [D132 & D124 Daten-Protokoll](http://slotbaer.de/carrera-digital-124-132/12-d132-d124-daten-protokoll.html),
  die Protokoll-Beschreibung, auf der dieses Projekt aufbaut
- Peter Niehues, [Carrera Hacks](http://www.wasserstoffe.de/carrera-hacks/): Manchester-Codierung und -Decodierung
- [Perfboard Designer](https://perfboarddesigner.com): Lochraster-Layout

## Lizenz
© 2026 Tenvain. Dieses Projekt (Firmware, Schaltplan, Lochraster-Layout, Gehäuse und Dokumentation) steht unter
der Lizenz [CC BY-NC-SA 4.0](LICENSE) (Creative Commons Namensnennung – Nicht kommerziell – Weitergabe unter
gleichen Bedingungen 4.0):

- **Erlaubt:** nachbauen, benutzen, verändern und weitergeben, auch deine Änderungen.
- **Pflicht:** dieses Projekt nennen („D132 Car Programmer by Tenvain“, mit Link) und veränderte Versionen unter
  derselben Lizenz weitergeben.
- **Nicht erlaubt:** kommerzielle Nutzung, also kein Verkauf von Geräten, Bausätzen, gedruckten Gehäusen oder
  Firmware.

Fremde Bibliotheken der Firmware (U8g2, Arduino-ESP32, ESP-IDF) behalten ihre eigenen Lizenzen. Verbindlich ist
der englische Lizenztext in [LICENSE](LICENSE).

## Marken
Dies ist ein unabhängiges Hobbyprojekt. Es steht in keiner Verbindung zu Carrera oder dessen Inhaber und wird von
diesen weder unterstützt noch gesponsert. Carrera und Carrera Digital sind Marken ihres jeweiligen Inhabers und
werden hier nur verwendet, um zu beschreiben, womit das Gerät funktioniert.
