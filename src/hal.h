/// @file hal.h
/// Input hardware: rotary encoder (KY-040 or EC11) and its push button.
///
/// The encoder is read in interrupts, the button is polled and debounced by
/// readButton(). Pins and timings come from include/config.h.
#pragma once

#include <stdint.h>

namespace input {

/// Result of readButton().
enum class Button : uint8_t {
  None,       ///< Nothing happened since the last call.
  Click,      ///< Short press, reported on release.
  LongPress,  ///< Held for cfg::kLongPressMs, reported once while still held.
};

/// Configures the pins (internal pull-ups) and attaches the encoder interrupts.
/// A button that is already held at power-up is ignored until it is released,
/// so holding it to open the settings does not also count as a click.
void begin();

/// Reverses the turning direction (default from cfg::kEncoderReverse,
/// changed in the settings menu).
void setReverse(bool reverse);

/// Detents turned since the last call; positive = clockwise (unless reversed).
/// Partial steps between two detents are kept for the next call.
int readDelta();

/// Debounces the button and returns at most one event per call.
/// Call it regularly, e.g. once per loop() run.
Button readButton();

/// Raw button state, true while pressed (not debounced).
bool buttonDown();

}  // namespace input
