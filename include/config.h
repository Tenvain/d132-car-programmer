/// @file config.h
/// Pins and tunables. Hardware: Wemos S2 Mini (ESP32-S2), see hardware/README.md.
#pragma once

#include <stdint.h>

/// Compile-time configuration.
namespace cfg {

/// Shown on the power-on screen. Set from the Git tag by tools/git_version.py
/// (e.g. tag v1.2 -> "1.2"); "dev" when built without a version tag.
#ifndef FIRMWARE_VERSION
#define FIRMWARE_VERSION "dev"
#endif
constexpr const char* kFirmwareVersion = FIRMWARE_VERSION;

// ---- Pins (Wemos S2 Mini, perfboard layout) --------------------------------
// Chosen for easy routing on the perfboard. The ESP32-S2 straps only on
// GPIO0/45/46, so none of these matter at boot. GPIO39 is a JTAG pin after
// reset and becomes a normal GPIO with pinMode().
constexpr int kPinEncA = 2;     ///< Encoder A (CLK).
constexpr int kPinEncSw = 35;   ///< Encoder push button (active low, internal pull-up).
constexpr int kPinEncB = 39;    ///< Encoder B (DT).
constexpr int kPinSda = 3;      ///< OLED SDA.
constexpr int kPinScl = 5;      ///< OLED SCL.
constexpr int kPinTrack = 1;    ///< Gate of the IRLZ44N, high = contacts powered.
constexpr bool kEncoderReverse = true;  ///< Default direction (A/B swapped on this layout), changeable in the menu.

// ---- Timing --------------------------------------------------------------------
constexpr uint32_t kSplashMs = 2500;      ///< Power-on screen; a click or turn skips it.
constexpr uint32_t kSplashDriveMs = 2200; ///< Time the car on the power-on screen needs to cross it.
constexpr uint32_t kResultShowMs = 3000;  ///< "Done" / "Cancelled" / restart notice.

// ---- Input -------------------------------------------------------------------
constexpr int kEncoderStepsPerDetent = 4;  ///< Quadrature steps per detent; 2 for some KY-040 modules.
constexpr uint32_t kLongPressMs = 700;     ///< Hold time for a long press.
constexpr uint32_t kDebounceMs = 25;       ///< Button debounce time.

}  // namespace cfg
