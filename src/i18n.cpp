/// @file i18n.cpp
/// The display texts in all six languages.
///
/// To add a language: add it to i18n::Lang before kLangCount, add a block
/// here in the same order, then send `t` on the serial port to check that
/// every text fits on the display.
#include "i18n.h"

namespace i18n {

namespace {

const Texts kTexts[kLangCount] = {
    // ---- Deutsch ----
    {
        "Deutsch",
        {"Regler", "Speed", "Bremse"},
        {"Regler wählen", "Speed", "Bremse"},
        {"R", "S", "B"},
        "lang drücken = schreiben",
        "Schreibe ...",
        "Fertig", "Geschrieben", "Lichter blinken?",
        "Abbruch", "Abgebrochen", "Werte evtl. unvollständig",
        "Neustart", "Unterspannung", "Absturz", "vorher Spannungseinbruch?",
        "Einstellungen", "Sprache", "Drehrichtung", "Display", "Speichern",
        "normal", "umgekehrt", "normal", "gedreht",
    },
    // ---- English ----
    {
        "English",
        {"Ctrl", "Speed", "Brake"},
        {"Choose controller", "Speed", "Brake"},
        {"C", "S", "B"},
        "long press = write",
        "Writing ...",
        "Done", "Written", "Lights flashing?",
        "Cancelled", "Cancelled", "Values may be incomplete",
        "Restart", "Low voltage", "Crash", "Supply dip before?",
        "Settings", "Language", "Direction", "Display", "Save",
        "normal", "reversed", "normal", "rotated",
    },
    // ---- Français ----
    {
        "Français",
        {"Poignée", "Vitesse", "Frein"},
        {"Choisir poignée", "Vitesse", "Frein"},
        {"P", "V", "F"},
        "appui long = écrire",
        "Écriture ...",
        "Terminé", "Écrit", "Feux clignotent ?",
        "Annulé", "Annulé", "Valeurs incomplètes ?",
        "Redémarrage", "Sous-tension", "Plantage", "Chute de tension ?",
        "Réglages", "Langue", "Sens", "Écran", "Enregistrer",
        "normal", "inversé", "normal", "tourné",
    },
    // ---- Italiano ----
    {
        "Italiano",
        {"Pulsant.", "Velocità", "Freno"},
        {"Scegli pulsantiera", "Velocità", "Freno"},
        {"P", "V", "F"},
        "premi a lungo = scrivi",
        "Scrittura ...",
        "Fatto", "Scritto", "Luci lampeggiano?",
        "Annullato", "Annullato", "Valori forse incompleti",
        "Riavvio", "Sottotensione", "Crash", "Calo di tensione?",
        "Impostazioni", "Lingua", "Direzione", "Display", "Salva",
        "normale", "invertita", "normale", "ruotato",
    },
    // ---- Español ----
    {
        "Español",
        {"Mando", "Veloc.", "Freno"},
        {"Elegir mando", "Velocidad", "Freno"},
        {"M", "V", "F"},
        "pulsar largo = escribir",
        "Escribiendo ...",
        "Hecho", "Escrito", "¿Parpadean las luces?",
        "Cancelado", "Cancelado", "¿Valores incompletos?",
        "Reinicio", "Baja tensión", "Fallo", "¿Caída de tensión?",
        "Ajustes", "Idioma", "Dirección", "Pantalla", "Guardar",
        "normal", "invertida", "normal", "girada",
    },
    // ---- Nederlands ----
    {
        "Nederlands",
        {"Regelaar", "Snelheid", "Rem"},
        {"Kies regelaar", "Snelheid", "Rem"},
        {"R", "S", "Rm"},
        "lang drukken = schrijven",
        "Schrijven ...",
        "Klaar", "Geschreven", "Lichten knipperen?",
        "Afgebroken", "Afgebroken", "Waarden onvolledig?",
        "Herstart", "Onderspanning", "Crash", "Spanningsdip vooraf?",
        "Instellingen", "Taal", "Draairichting", "Display", "Opslaan",
        "normaal", "omgekeerd", "normaal", "gedraaid",
    },
};

}  // namespace

const Texts& texts(Lang lang) { return kTexts[lang < kLangCount ? lang : kGerman]; }

}  // namespace i18n
