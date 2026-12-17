/// @file hal.cpp
/// Encoder decoding (interrupts) and button debouncing (polled).
#include "hal.h"

#include <Arduino.h>

#include "config.h"

// ---------------------------------------------------------------------------
namespace input {

namespace {
volatile int32_t gPosition = 0;  ///< Encoder position in quadrature steps (written by the ISR).
volatile uint8_t gState = 0;     ///< Last A/B state seen by the ISR.
int32_t gReported = 0;           ///< Position already returned by readDelta().

bool gStableDown = false;    ///< Debounced button state.
bool gLastRaw = false;       ///< Raw state at the last call, to detect changes.
uint32_t gLastChangeMs = 0;  ///< Time of the last raw change (debounce start).
uint32_t gDownSinceMs = 0;   ///< Time the debounced press began.
bool gLongFired = false;     ///< LongPress already reported for this press.

bool gReverse = cfg::kEncoderReverse;  ///< Turning direction reversed.

/// Encoder interrupt on every edge of A or B. Looks up the step (-1, 0, +1)
/// in a quadrature table, which also ignores contact bounce.
void IRAM_ATTR onEncoder() {
  // Quadrature state table: index = (previous << 2) | current.
  static const int8_t kTable[16] = {0, -1, 1, 0, 1, 0, 0, -1, -1, 0, 0, 1, 0, 1, -1, 0};
  const uint8_t s = static_cast<uint8_t>((digitalRead(cfg::kPinEncA) << 1) | digitalRead(cfg::kPinEncB));
  gPosition += kTable[(gState << 2) | s];
  gState = s;
}
}  // namespace

void begin() {
  pinMode(cfg::kPinEncA, INPUT_PULLUP);
  pinMode(cfg::kPinEncB, INPUT_PULLUP);
  pinMode(cfg::kPinEncSw, INPUT_PULLUP);
  gState = static_cast<uint8_t>((digitalRead(cfg::kPinEncA) << 1) | digitalRead(cfg::kPinEncB));
  attachInterrupt(digitalPinToInterrupt(cfg::kPinEncA), onEncoder, CHANGE);
  attachInterrupt(digitalPinToInterrupt(cfg::kPinEncB), onEncoder, CHANGE);
  // Button held during power-up: ignore until released.
  gStableDown = gLastRaw = buttonDown();
  gLongFired = gStableDown;
}

void setReverse(bool reverse) { gReverse = reverse; }

int readDelta() {
  noInterrupts();
  const int32_t pos = gPosition;
  interrupts();
  const int32_t detents = (pos - gReported) / cfg::kEncoderStepsPerDetent;
  gReported += detents * cfg::kEncoderStepsPerDetent;
  return gReverse ? -detents : detents;
}

bool buttonDown() { return digitalRead(cfg::kPinEncSw) == LOW; }

Button readButton() {
  const uint32_t now = millis();
  const bool raw = buttonDown();
  if (raw != gLastRaw) {
    gLastRaw = raw;
    gLastChangeMs = now;
  }
  if (now - gLastChangeMs < cfg::kDebounceMs || raw == gStableDown) {
    if (gStableDown && !gLongFired && now - gDownSinceMs >= cfg::kLongPressMs) {
      gLongFired = true;
      return Button::LongPress;
    }
    return Button::None;
  }
  gStableDown = raw;
  if (raw) {
    gDownSinceMs = now;
    gLongFired = false;
    return Button::None;
  }
  const bool wasLong = gLongFired;
  gLongFired = false;
  return wasLong ? Button::None : Button::Click;
}

}  // namespace input
