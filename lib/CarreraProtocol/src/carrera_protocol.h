/// @file carrera_protocol.h
/// Carrera Digital 124/132 track protocol: word encoding, Manchester line
/// coding, the 10-word cycle and the programming sequence.
///
/// The library is hardware independent so it can be unit tested on the host
/// (`pio test -e native`). The firmware's track driver (src/track_driver.cpp)
/// only turns the words built here into pulses on the contacts.
///
/// References: slotbaer.de "D132 & D124 Daten-Protokoll", wasserstoffe.de
/// "Carrera Hacks" (Manchester encode/decode), see Credits in README.md.
/// German names in quotes are the terms used by those sources.
#pragma once

#include <stddef.h>
#include <stdint.h>

namespace carrera {

/// Duration of one Manchester half bit: 10 kBaud => 2 x 50 us per bit.
constexpr uint32_t kHalfBitUs = 50;
/// Time from the start of one word to the start of the next (7.5 ms).
constexpr uint32_t kWordPeriodUs = 7500;
/// Words per cycle; a full cycle therefore takes 10 x 7.5 ms = 75 ms.
constexpr int kSlotsPerCycle = 10;
/// Highest controller address. Controller 1..6 on the CU equals address 0..5.
constexpr uint8_t kMaxAddress = 5;

/// One data word on the track.
///
/// `bits` holds `length` bits that are transmitted MSB first. The most
/// significant transmitted bit (bit `length - 1`) is always the start bit (1).
struct Word {
  uint16_t bits;   ///< Payload including the start bit, right-aligned.
  uint8_t length;  ///< Number of bits to transmit (8, 10 or 13 for the words used here).

  /// Two words are equal when they have the same bits and the same length.
  bool operator==(const Word& o) const { return bits == o.bits && length == o.length; }
};

/// Command numbers of the programming word (field P0-P4).
enum Command : uint8_t {
  kCmdSpeed = 0,   ///< Maximum speed, value 0..15.
  kCmdBrake = 1,   ///< Brake strength, value 0..15.
  kCmdFuel = 2,    ///< Tank size, value 0..15 (not used by the programmer).
  kCmdReset = 3,   ///< Part of the reset word, see resetWord().
  kCmdNormal = 4,  ///< "Normal operation": sent while nothing is programmed.
};

/// Builds a controller word ("Reglerdatenwort"):
/// `1 R2 R1 R0 SW G3 G2 G1 G0 TA` (10 bit, MSB first).
/// @param address     Controller address 0..5 (controller 1..6).
/// @param throttle    Throttle position 0..15 (the programmer always sends 0).
/// @param lanePressed True while the lane-change button is held (SW is sent active low).
/// @param tankActive  Fuel mode flag TA.
Word controllerWord(uint8_t address, uint8_t throttle, bool lanePressed, bool tankActive);

/// Builds the pace/ghost car word ("Pace-/Ghostcar-Datenwort"):
/// `1 1 1 1 KFR TK FR NH PC TA` (10 bit, MSB first).
/// @param noRelease  KFR: true while a programming mode or the start sequence is active;
///                   FR is sent as its inverse.
/// @param toggle     TK: toggles every cycle during a race (unused here).
/// @param paceIn     NH: pace car returns to the pit lane.
/// @param paceActive PC: pace car is active.
/// @param tankActive TA: fuel mode is on.
Word paceWord(bool noRelease, bool toggle, bool paceIn, bool paceActive, bool tankActive);

/// Builds the activity word ("Aktivdatenwort"): `1 R0 R1 R2 R3 R4 R5 IE` (8 bit).
/// @param pressedMask Bit n set = throttle of address n is pressed. IE is set if any is.
Word activityWord(uint8_t pressedMask);

/// Builds a programming word ("Programmierdatenwort"):
/// `1 W0-W3 P0-P4 R0-R2` (13 bit, every field transmitted LSB first).
/// @param value   Value 0..15, e.g. the speed or brake level.
/// @param command Command number, see Command.
/// @param address Target address 0..7 (0..5 = controller 1..6).
Word programmingWord(uint8_t value, uint8_t command, uint8_t address);

/// Reset word ($10C3) that the 2008 Black Box sends once when it leaves the
/// programming mode. The programmer sends it at the end of every job.
Word resetWord();

// ---------------------------------------------------------------------------
// Manchester line coding

/// A stretch of constant line level.
///
/// Manchester coding as used by Carrera: logical 1 = high then low (falling
/// edge in the middle of the bit), logical 0 = low then high. The line idles
/// high, which means the contacts are powered.
struct Run {
  bool level;   ///< true = high (contacts powered), false = low (0 V).
  uint16_t us;  ///< Duration in microseconds, a multiple of kHalfBitUs.
};

/// Converts a word into level runs. Adjacent half bits with the same level are
/// merged, so the result can be handed to a pulse generator directly.
/// @param word The word to encode.
/// @param out  Buffer for the runs.
/// @param max  Capacity of `out`; 2 * word.length is always enough.
/// @return Number of runs written, or 0 if `max` is too small.
size_t toRuns(const Word& word, Run* out, size_t max);

// ---------------------------------------------------------------------------
// Cycle

/// What the programmer sends during one 75 ms cycle.
struct CycleCommand {
  bool trackOn = true;         ///< false: contacts held at 0 V for the whole cycle ("car lifted").
  int8_t pressedAddress = -1;  ///< Address whose lane-change button is "pressed", -1 = none.
  bool hasProg = false;        ///< true: `prog` replaces the idle programming word.
  Word prog{0, 0};             ///< Programming word to send when `hasProg` is set.
};

/// Builds the 10 words of a cycle in the order the CU uses:
/// Prog, Pace, Activity, C0, C4, C1, C5, C2, Activity, C3.
/// @param cmd             What to send in this cycle.
/// @param programmingMode Sets KFR in the pace word (pace and ghost cars stop).
/// @param idleCounter     Selects the rotating "normal operation" programming
///                        word ($1820, $1824, ...) when `cmd.hasProg` is false;
///                        increment it once per cycle.
/// @param out             Receives the 10 words.
void buildCycle(const CycleCommand& cmd, bool programmingMode, uint8_t idleCounter,
                Word out[kSlotsPerCycle]);

// ---------------------------------------------------------------------------
// Programming sequence

/// Phase of a ProgrammingJob (also used by the host tests).
enum class Phase : uint8_t {
  Idle,     ///< No job has run yet.
  PowerUp,  ///< Contacts on, decoder starts up.
  CodeId,   ///< Lane-change button presses that assign the controller number.
  Lift,     ///< Contacts off: simulates lifting the car between the presses.
  Speed,    ///< Sending the speed value.
  Brake,    ///< Sending the brake value.
  Finish,   ///< Reset word and a short pause.
  Done,     ///< Job finished completely.
};

/// Timing of a ProgrammingJob in cycles of 75 ms. The defaults are the values
/// that worked with Carrera and MPL decoders.
struct Timing {
  uint16_t powerUpCycles = 7;     ///< Let the decoder boot before the first press (525 ms).
  uint8_t pressesPerPhase = 2;    ///< Lane-change button presses before and after the lift.
  uint16_t pressCycles = 2;       ///< Button held (150 ms).
  uint16_t releaseCycles = 2;     ///< Button released (150 ms).
  uint16_t liftCycles = 7;        ///< Contacts at 0 V, simulates lifting the car (525 ms).
  uint16_t afterLiftCycles = 4;   ///< Decoder reboot after the lift (300 ms).
  uint16_t progRepeats = 2;       ///< Every programming word is sent twice, like the CU does.
  uint16_t gapCycles = 2;         ///< Idle cycles between the steps.
  uint16_t afterCodeCycles = 20;  ///< After coding the car confirms with a short motor jerk (1.5 s).
  uint16_t finishCycles = 7;      ///< Idle cycles at the end, the car shows its blink.
};

/// The values to write into a car.
struct ProgramSettings {
  uint8_t address = 0;  ///< Controller address 0..5 (controller 1..6).
  uint8_t speed = 15;   ///< Maximum speed 0..15.
  uint8_t brake = 15;   ///< Brake strength 0..15.
};

/// Plans and runs the complete programming sequence, one cycle at a time.
///
/// start() turns the settings into a list of steps: power up, assign the
/// controller number the way the CU's CODE button does (2x lane-change button,
/// contacts off, 2x lane-change button), then write speed and brake and finish
/// with the reset word. nextCycle() is called every 75 ms by the track driver
/// and returns what to send in that cycle.
///
/// The class does no I/O and allocates nothing, so it can run in a timer
/// callback. It is not thread safe: guard concurrent access from outside.
class ProgrammingJob {
 public:
  /// Plans a new job and starts it; a running job is replaced.
  /// @param settings Controller, speed and brake to write. Out-of-range
  ///                 values are clamped or masked to the allowed range.
  /// @param timing   Step durations, see Timing.
  void start(const ProgramSettings& settings, const Timing& timing = Timing());

  /// Stops the job. Following calls to nextCycle() return idle cycles.
  void cancel();

  /// Returns the command for the next cycle and advances the job by one cycle.
  /// When no job is running an idle cycle (contacts on, nothing pressed) is returned.
  CycleCommand nextCycle();

  /// True while the job still has cycles to send.
  bool running() const { return running_; }

  /// Current phase; Phase::Done after the last cycle was sent.
  Phase phase() const;

  /// Progress of the current job, 0..100.
  uint8_t progressPercent() const;

  /// Number of cycles the current job takes in total.
  uint16_t totalCycles() const { return totalCycles_; }

 private:
  /// What a step does in each of its cycles.
  enum class StepType : uint8_t {
    Idle,      ///< Contacts on, nothing pressed.
    Press,     ///< Lane-change button of the target address pressed.
    TrackOff,  ///< Contacts at 0 V.
    Prog,      ///< Send `prog` as the programming word.
  };

  /// One entry of the planned sequence.
  struct Step {
    StepType type;    ///< What to send.
    Phase phase;      ///< Phase reported while this step runs.
    uint16_t cycles;  ///< How many cycles the step lasts.
    Word prog;        ///< Programming word for StepType::Prog.
  };

  /// Upper bound for the planned steps (the default timing needs about 20).
  static constexpr size_t kMaxSteps = 48;

  /// Appends a step to the plan. Steps with 0 cycles and steps beyond
  /// kMaxSteps are ignored.
  void add(StepType type, Phase phase, uint16_t cycles, Word prog = Word{0, 0});

  Step steps_[kMaxSteps];     ///< The planned sequence.
  size_t stepCount_ = 0;      ///< Number of valid entries in steps_.
  size_t stepIndex_ = 0;      ///< Step that the next cycle belongs to.
  uint16_t cycleInStep_ = 0;  ///< Cycles already sent of the current step.
  uint16_t totalCycles_ = 0;  ///< Sum of all step durations.
  uint16_t doneCycles_ = 0;   ///< Cycles sent so far.
  uint8_t address_ = 0;       ///< Target address of the job.
  bool running_ = false;      ///< True until the last cycle was sent or cancel() was called.
};

}  // namespace carrera
