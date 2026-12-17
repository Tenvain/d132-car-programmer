/// @file i18n.h
/// All texts shown on the display, in six languages.
#pragma once

#include <stdint.h>

namespace i18n {

/// Display languages. The order is the order in the settings menu and the
/// value stored in flash, so only append new languages before kLangCount.
enum Lang : uint8_t {
  kGerman,     ///< Deutsch (default).
  kEnglish,    ///< English.
  kFrench,     ///< Français.
  kItalian,    ///< Italiano.
  kSpanish,    ///< Español.
  kDutch,      ///< Nederlands.
  kLangCount,  ///< Number of languages, not a language.
};

/// The texts of one language.
///
/// Space on the 128 px display (fonts are fixed-width unless noted):
///   header 6x10 font: 21 chars        footer / menu 5x8 font: 25 chars
///   field label 5x8 font: 8 chars     headline helvB12 (proportional): about 14 chars
/// Sending `t` on the serial port measures every text with the real fonts and
/// lists the ones that do not fit.
struct Texts {
  const char* langName;        ///< Name of the language in itself, for the menu.
  const char* fieldLabel[3];   ///< Column heads: controller, speed, brake.
  const char* fieldTitle[3];   ///< Header while that field is active.
  const char* fieldLetter[3];  ///< Short forms for the summary line "R1 · S8 · B8".
  const char* homeFooter;      ///< Hint at the bottom of the main screen.
  const char* writing;         ///< Header while writing.
  const char* doneTitle;       ///< "Done" screen: header.
  const char* doneHeadline;    ///< "Done" screen: big line.
  const char* doneFooter;      ///< "Done" screen: hint.
  const char* cancelTitle;     ///< "Cancelled" screen: header.
  const char* cancelHeadline;  ///< "Cancelled" screen: big line.
  const char* cancelFooter;    ///< "Cancelled" screen: hint.
  const char* restartTitle;    ///< Notice after an unexpected restart: header.
  const char* reasonBrownout;  ///< Restart caused by low supply voltage.
  const char* reasonCrash;     ///< Restart caused by a crash or watchdog.
  const char* restartFooter;   ///< Hint on the restart notice.
  const char* settingsTitle;   ///< Settings menu: header.
  const char* itemLanguage;    ///< Menu row: language.
  const char* itemDirection;   ///< Menu row: encoder direction.
  const char* itemDisplay;     ///< Menu row: display rotation.
  const char* itemSave;        ///< Menu row: save and leave.
  const char* dirNormal;       ///< Value: normal direction.
  const char* dirReversed;     ///< Value: reversed direction.
  const char* dispNormal;      ///< Value: display not rotated.
  const char* dispRotated;     ///< Value: display rotated by 180°.
};

/// Texts of a language; falls back to German for an invalid value.
const Texts& texts(Lang lang);

}  // namespace i18n
