/// @file test_protocol.cpp
/// Host unit tests of the protocol library: `pio test -e native`.
#include <unity.h>

#include "carrera_protocol.h"

using namespace carrera;

void setUp() {}
void tearDown() {}

// Reference values from slotbaer.de (D132 & D124 Daten-Protokoll).
/// Programming words match words recorded from a real Black Box (slotbaer.de).
void test_programming_word_matches_black_box_dumps() {
  // "Normaler Betrieb" with value 1 and consecutive addresses.
  const uint16_t expected[] = {0x1820, 0x1824, 0x1822, 0x1826, 0x1821, 0x1825, 0x1823, 0x1827};
  for (uint8_t a = 0; a < 8; ++a) {
    TEST_ASSERT_EQUAL_HEX16(expected[a], programmingWord(1, kCmdNormal, a).bits);
    TEST_ASSERT_EQUAL_UINT8(13, programmingWord(1, kCmdNormal, a).length);
  }
  // Start button on 2008 BB: command 0 (speed), value 5, address 6.
  TEST_ASSERT_EQUAL_HEX16(0x1A03, programmingWord(5, kCmdSpeed, 6).bits);
  // Reset.
  TEST_ASSERT_EQUAL_HEX16(0x10C3, resetWord().bits);
}

/// Bit layout of the controller word, including the active-low lane button.
void test_controller_word_layout() {
  // 1 R2 R1 R0 SW G3..G0 TA
  Word w = controllerWord(0, 0, false, false);
  TEST_ASSERT_EQUAL_HEX16(0x220, w.bits);  // 1 000 1 0000 0
  TEST_ASSERT_EQUAL_UINT8(10, w.length);
  w = controllerWord(5, 15, true, true);
  TEST_ASSERT_EQUAL_HEX16(0x200 | (5 << 6) | (15 << 1) | 1, w.bits);
}

/// Pace word in programming and normal mode, activity word with the IE bit.
void test_pace_and_activity_words() {
  // Programming mode: KFR=1, FR=0, NH=1.
  TEST_ASSERT_EQUAL_HEX16(0x3E4, paceWord(true, false, true, false, false).bits);
  // Normal: KFR=0, FR=1.
  TEST_ASSERT_EQUAL_HEX16(0x3C8, paceWord(false, false, false, false, false).bits);
  TEST_ASSERT_EQUAL_HEX16(0x80, activityWord(0).bits);
  TEST_ASSERT_EQUAL_HEX16(0x80 | 0x40 | 0x01, activityWord(0x01).bits);  // R0 + IE
  TEST_ASSERT_EQUAL_HEX16(0x80 | 0x02 | 0x01, activityWord(0x20).bits);  // R5 + IE
}

/// Manchester encoding: levels, merged half bits and total word duration.
void test_manchester_runs() {
  // Word "1 0" : H L | L H  =>  H50 L100 H50
  Run runs[8];
  size_t n = toRuns(Word{0b10, 2}, runs, 8);
  TEST_ASSERT_EQUAL(3, n);
  TEST_ASSERT_TRUE(runs[0].level);
  TEST_ASSERT_EQUAL(50, runs[0].us);
  TEST_ASSERT_FALSE(runs[1].level);
  TEST_ASSERT_EQUAL(100, runs[1].us);
  TEST_ASSERT_TRUE(runs[2].level);
  TEST_ASSERT_EQUAL(50, runs[2].us);
  // Total duration is always length * 100 us.
  Run big[26];
  n = toRuns(programmingWord(9, 1, 3), big, 26);
  uint32_t total = 0;
  for (size_t i = 0; i < n; ++i) total += big[i].us;
  TEST_ASSERT_EQUAL_UINT32(1300, total);
  // Buffer too small => 0.
  TEST_ASSERT_EQUAL(0, toRuns(programmingWord(9, 1, 3), big, 2));
}

/// A cycle has the CU word order and presses the lane button of the right address.
void test_cycle_order() {
  Word w[kSlotsPerCycle];
  CycleCommand cmd;
  cmd.pressedAddress = 2;
  buildCycle(cmd, true, 3, w);
  TEST_ASSERT_EQUAL_HEX16(programmingWord(1, kCmdNormal, 3).bits, w[0].bits);
  TEST_ASSERT_EQUAL_HEX16(paceWord(true, false, true, false, false).bits, w[1].bits);
  TEST_ASSERT_EQUAL_UINT8(8, w[2].length);
  const uint8_t order[] = {0, 4, 1, 5, 2};
  for (int i = 0; i < 5; ++i) {
    TEST_ASSERT_EQUAL_HEX16(controllerWord(order[i], 0, order[i] == 2, false).bits, w[3 + i].bits);
  }
  TEST_ASSERT_EQUAL_UINT8(8, w[8].length);
  TEST_ASSERT_EQUAL_HEX16(controllerWord(3, 0, false, false).bits, w[9].bits);
}

/// A full job: presses, lift, speed and brake twice each, reset word, then idle.
void test_programming_job_sequence() {
  ProgrammingJob job;
  ProgramSettings s;
  s.address = 2;
  s.speed = 12;
  s.brake = 7;
  Timing t;
  job.start(s, t);
  TEST_ASSERT_TRUE(job.running());

  int presses = 0, offCycles = 0, speedWords = 0, brakeWords = 0, resets = 0;
  bool prevPressed = false, sawOffBeforeSpeed = false, speedBeforeBrake = false;
  int cycles = 0;
  while (job.running() && cycles < 1000) {
    CycleCommand c = job.nextCycle();
    ++cycles;
    const bool pressed = c.pressedAddress == 2;
    TEST_ASSERT_TRUE(c.pressedAddress == -1 || pressed);
    if (pressed && !prevPressed) ++presses;
    prevPressed = pressed;
    if (!c.trackOn) {
      ++offCycles;
      if (speedWords == 0) sawOffBeforeSpeed = true;
    }
    if (c.hasProg) {
      if (c.prog == programmingWord(12, kCmdSpeed, 2)) ++speedWords;
      if (c.prog == programmingWord(7, kCmdBrake, 2)) {
        ++brakeWords;
        speedBeforeBrake = speedWords == 2;
      }
      if (c.prog == resetWord()) ++resets;
    }
  }
  TEST_ASSERT_FALSE(job.running());
  TEST_ASSERT_EQUAL(job.totalCycles(), cycles);
  TEST_ASSERT_EQUAL(4, presses);  // 2x before and 2x after the lift
  TEST_ASSERT_EQUAL(t.liftCycles, offCycles);
  TEST_ASSERT_TRUE(sawOffBeforeSpeed);
  TEST_ASSERT_EQUAL(2, speedWords);
  TEST_ASSERT_EQUAL(2, brakeWords);
  TEST_ASSERT_TRUE(speedBeforeBrake);
  TEST_ASSERT_EQUAL(1, resets);
  TEST_ASSERT_EQUAL(100, job.progressPercent());
  TEST_ASSERT_EQUAL(static_cast<int>(Phase::Done), static_cast<int>(job.phase()));

  // Idle after finishing: track on, nothing pressed.
  CycleCommand idle = job.nextCycle();
  TEST_ASSERT_TRUE(idle.trackOn);
  TEST_ASSERT_EQUAL(-1, idle.pressedAddress);
  TEST_ASSERT_FALSE(idle.hasProg);
}

int main(int, char**) {
  UNITY_BEGIN();
  RUN_TEST(test_programming_word_matches_black_box_dumps);
  RUN_TEST(test_controller_word_layout);
  RUN_TEST(test_pace_and_activity_words);
  RUN_TEST(test_manchester_runs);
  RUN_TEST(test_cycle_order);
  RUN_TEST(test_programming_job_sequence);
  return UNITY_END();
}
