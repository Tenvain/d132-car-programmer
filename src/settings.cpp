/// @file settings.cpp
/// Settings stored with the Arduino Preferences library (ESP32 NVS).
#include "settings.h"

#include <Preferences.h>

#include "config.h"

namespace settings {

namespace {
constexpr const char* kNamespace = "settings";  ///< NVS namespace of all keys.
}

Settings load() {
  Preferences prefs;
  prefs.begin(kNamespace, true);
  Settings s;
  const uint8_t lang = prefs.getUChar("lang", i18n::kGerman);
  s.lang = lang < i18n::kLangCount ? static_cast<i18n::Lang>(lang) : i18n::kGerman;
  s.encoderReverse = prefs.getBool("rev", cfg::kEncoderReverse);
  s.rotateDisplay = prefs.getBool("rot", false);
  prefs.end();
  return s;
}

void save(const Settings& s) {
  Preferences prefs;
  prefs.begin(kNamespace, false);
  prefs.putUChar("lang", s.lang);
  prefs.putBool("rev", s.encoderReverse);
  prefs.putBool("rot", s.rotateDisplay);
  prefs.end();
}

}  // namespace settings
