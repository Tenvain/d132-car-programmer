/// @file settings.h
/// User settings kept in flash (NVS), changed in the menu at power-on.
///
/// Controller, speed and brake are deliberately NOT stored: they always start
/// at 1 / 8 / 8.
#pragma once

#include <stdint.h>

#include "i18n.h"

namespace settings {

/// Everything the settings menu can change.
struct Settings {
  i18n::Lang lang;      ///< Display language.
  bool encoderReverse;  ///< Turning direction of the encoder reversed.
  bool rotateDisplay;   ///< Display rotated by 180°, for a case mounted the other way round.
};

/// Loads the stored settings. Values that were never stored get the defaults:
/// German, cfg::kEncoderReverse, not rotated.
Settings load();

/// Stores all settings in flash.
void save(const Settings& s);

}  // namespace settings
