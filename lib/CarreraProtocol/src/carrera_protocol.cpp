/// @file carrera_protocol.cpp
/// Implementation of the Carrera track protocol, see carrera_protocol.h.
#include "carrera_protocol.h"

namespace carrera {

namespace {

/// Mirrors the lowest `width` bits of `value` (bit 0 becomes bit width-1).
/// Used for the programming word, whose fields are sent LSB first while the
/// word as a whole is sent MSB first.
uint16_t reverseBits(uint16_t value, uint8_t width) {
  uint16_t out = 0;
  for (uint8_t i = 0; i < width; ++i) {
    out = static_cast<uint16_t>((out << 1) | ((value >> i) & 1u));
  }
  return out;
}

/// Order of the six controller words within a cycle, as the CU sends them.
constexpr uint8_t kCycleAddressOrder[] = {0, 4, 1, 5, 2, 3};

}  // namespace

// ---------------------------------------------------------------------------
// Words

Word controllerWord(uint8_t address, uint8_t throttle, bool lanePressed, bool tankActive) {
  uint16_t bits = 1u << 9;
  bits |= static_cast<uint16_t>(address & 0x7u) << 6;
  bits |= static_cast<uint16_t>(lanePressed ? 0u : 1u) << 5;  // SW is active low
  bits |= static_cast<uint16_t>(throttle & 0xFu) << 1;
  bits |= tankActive ? 1u : 0u;
  return Word{bits, 10};
}

Word paceWord(bool noRelease, bool toggle, bool paceIn, bool paceActive, bool tankActive) {
  uint16_t bits = (1u << 9) | (0x7u << 6);
  bits |= static_cast<uint16_t>(noRelease ? 1u : 0u) << 5;   // KFR
  bits |= static_cast<uint16_t>(toggle ? 1u : 0u) << 4;      // TK
  bits |= static_cast<uint16_t>(noRelease ? 0u : 1u) << 3;   // FR = !KFR
  bits |= static_cast<uint16_t>(paceIn ? 1u : 0u) << 2;      // NH
  bits |= static_cast<uint16_t>(paceActive ? 1u : 0u) << 1;  // PC
  bits |= tankActive ? 1u : 0u;                               // TA
  return Word{bits, 10};
}

Word activityWord(uint8_t pressedMask) {
  uint16_t bits = 1u << 7;
  for (uint8_t a = 0; a < 6; ++a) {
    if (pressedMask & (1u << a)) bits |= static_cast<uint16_t>(1u << (6 - a));
  }
  if (pressedMask & 0x3Fu) bits |= 1u;  // IE
  return Word{bits, 8};
}

Word programmingWord(uint8_t value, uint8_t command, uint8_t address) {
  uint16_t bits = 1u << 12;
  bits |= static_cast<uint16_t>(reverseBits(value & 0xFu, 4) << 8);
  bits |= static_cast<uint16_t>(reverseBits(command & 0x1Fu, 5) << 3);
  bits |= reverseBits(address & 0x7u, 3);
  return Word{bits, 13};
}

Word resetWord() { return programmingWord(0, kCmdReset, 6); }  // == $10C3

// ---------------------------------------------------------------------------
// Manchester

size_t toRuns(const Word& word, Run* out, size_t max) {
  size_t n = 0;
  for (int i = word.length - 1; i >= 0; --i) {
    const bool one = (word.bits >> i) & 1u;
    const bool halves[2] = {one, !one};
    for (bool level : halves) {
      if (n > 0 && out[n - 1].level == level) {
        out[n - 1].us = static_cast<uint16_t>(out[n - 1].us + kHalfBitUs);
      } else {
        if (n >= max) return 0;
        out[n++] = Run{level, static_cast<uint16_t>(kHalfBitUs)};
      }
    }
  }
  return n;
}

// ---------------------------------------------------------------------------
// Cycle

void buildCycle(const CycleCommand& cmd, bool programmingMode, uint8_t idleCounter,
                Word out[kSlotsPerCycle]) {
  const uint8_t pressedMask = 0;  // throttle is never pressed by the programmer
  const Word activity = activityWord(pressedMask);

  out[0] = cmd.hasProg ? cmd.prog : programmingWord(1, kCmdNormal, idleCounter & 0x7u);
  out[1] = paceWord(programmingMode, false, true, false, false);
  out[2] = activity;
  int slot = 3;
  for (uint8_t i = 0; i < 6; ++i) {
    const uint8_t address = kCycleAddressOrder[i];
    out[slot++] = controllerWord(address, 0, cmd.pressedAddress == address, false);
    if (address == 2) out[slot++] = activity;  // second activity word before C3
  }
}

// ---------------------------------------------------------------------------
// Programming job

void ProgrammingJob::add(StepType type, Phase phase, uint16_t cycles, Word prog) {
  if (stepCount_ >= kMaxSteps || cycles == 0) return;
  steps_[stepCount_++] = Step{type, phase, cycles, prog};
  totalCycles_ = static_cast<uint16_t>(totalCycles_ + cycles);
}

void ProgrammingJob::start(const ProgramSettings& s, const Timing& t) {
  stepCount_ = stepIndex_ = 0;
  cycleInStep_ = totalCycles_ = doneCycles_ = 0;
  address_ = s.address > kMaxAddress ? kMaxAddress : s.address;
  const uint8_t speed = s.speed & 0xFu;
  const uint8_t brake = s.brake & 0xFu;

  add(StepType::Idle, Phase::PowerUp, t.powerUpCycles);

  // Controller number, same as CU "CODE" / Black Box method:
  // 2x lane button, track off ("lift"), 2x lane button.
  for (uint8_t i = 0; i < t.pressesPerPhase; ++i) {
    add(StepType::Press, Phase::CodeId, t.pressCycles);
    add(StepType::Idle, Phase::CodeId, t.releaseCycles);
  }
  add(StepType::TrackOff, Phase::Lift, t.liftCycles);
  add(StepType::Idle, Phase::Lift, t.afterLiftCycles);
  for (uint8_t i = 0; i < t.pressesPerPhase; ++i) {
    add(StepType::Press, Phase::CodeId, t.pressCycles);
    add(StepType::Idle, Phase::CodeId, t.releaseCycles);
  }
  add(StepType::Idle, Phase::CodeId, t.afterCodeCycles);

  add(StepType::Prog, Phase::Speed, t.progRepeats, programmingWord(speed, kCmdSpeed, address_));
  add(StepType::Idle, Phase::Speed, t.gapCycles);
  add(StepType::Prog, Phase::Brake, t.progRepeats, programmingWord(brake, kCmdBrake, address_));
  add(StepType::Idle, Phase::Brake, t.gapCycles);

  add(StepType::Prog, Phase::Finish, 1, resetWord());
  add(StepType::Idle, Phase::Finish, t.finishCycles);

  running_ = stepCount_ > 0;
}

void ProgrammingJob::cancel() { running_ = false; }

CycleCommand ProgrammingJob::nextCycle() {
  CycleCommand cmd;
  if (!running_) return cmd;

  const Step& step = steps_[stepIndex_];
  switch (step.type) {
    case StepType::Idle: break;
    case StepType::Press: cmd.pressedAddress = static_cast<int8_t>(address_); break;
    case StepType::TrackOff: cmd.trackOn = false; break;
    case StepType::Prog:
      cmd.hasProg = true;
      cmd.prog = step.prog;
      break;
  }

  ++doneCycles_;
  if (++cycleInStep_ >= step.cycles) {
    cycleInStep_ = 0;
    if (++stepIndex_ >= stepCount_) running_ = false;
  }
  return cmd;
}

Phase ProgrammingJob::phase() const {
  if (!running_) return doneCycles_ > 0 && doneCycles_ >= totalCycles_ ? Phase::Done : Phase::Idle;
  return steps_[stepIndex_].phase;
}

uint8_t ProgrammingJob::progressPercent() const {
  if (totalCycles_ == 0) return 0;
  return static_cast<uint8_t>((static_cast<uint32_t>(doneCycles_) * 100u) / totalCycles_);
}

}  // namespace carrera
