/// @file track_driver.cpp
/// Track driver: esp_timer for the word timing, RMT for the bit timing.
#include "track_driver.h"

#include <Arduino.h>
#include <driver/rmt.h>
#include <esp_timer.h>

#include "config.h"

namespace track {

namespace {

constexpr rmt_channel_t kChannel = RMT_CHANNEL_0;  ///< RMT channel driving cfg::kPinTrack.
constexpr size_t kMaxRuns = 26;  ///< A 13 bit word has at most 26 half bits.

portMUX_TYPE gMux = portMUX_INITIALIZER_UNLOCKED;  ///< Guards gJob between timer task and main loop.
esp_timer_handle_t gTimer = nullptr;               ///< Periodic 7.5 ms timer.
bool gPowered = false;                             ///< True between powerOn() and powerOff().

// Owned by the timer callback; only the job is shared with the main loop (under gMux).
carrera::ProgrammingJob gJob;                   ///< The job being sent.
carrera::Word gWords[carrera::kSlotsPerCycle];  ///< Words of the current cycle.
carrera::CycleCommand gCmd;                     ///< Command of the current cycle.
uint8_t gSlot = 0;                              ///< Next word of the cycle, 0..9.
uint8_t gIdleCounter = 0;                       ///< Rotates the idle programming word.
bool gLineHigh = false;                         ///< Current RMT idle level (true = contacts on).
rmt_item32_t gItems[kMaxRuns / 2 + 1];          ///< RMT buffer, 2 runs per item.

/// Sets the level the RMT output holds between words: high = contacts
/// powered, low = 0 V. Only touches the hardware when the level changes.
void setIdle(bool high) {
  if (gLineHigh == high) return;
  rmt_set_idle_level(kChannel, true, high ? RMT_IDLE_LEVEL_HIGH : RMT_IDLE_LEVEL_LOW);
  gLineHigh = high;
}

/// Encodes one word into Manchester runs and starts sending it on the RMT
/// channel. Returns at once; the RMT hardware does the timing.
void sendWord(const carrera::Word& word) {
  carrera::Run runs[kMaxRuns];
  const size_t n = carrera::toRuns(word, runs, kMaxRuns);
  if (n == 0) return;
  size_t items = 0;
  for (size_t i = 0; i < n; i += 2) {
    rmt_item32_t& it = gItems[items++];
    it.level0 = runs[i].level;
    it.duration0 = runs[i].us;
    if (i + 1 < n) {
      it.level1 = runs[i + 1].level;
      it.duration1 = runs[i + 1].us;
    } else {
      it.level1 = 1;
      it.duration1 = 0;  // end marker
    }
  }
  rmt_write_items(kChannel, gItems, items, false);
}

/// Timer callback, every 7.5 ms. At the start of a cycle it fetches the next
/// command from the job and builds the 10 words; then it sends one word per
/// call, or holds the contacts at 0 V for a "lift" cycle.
void onWordTimer(void*) {
  if (gSlot == 0) {
    portENTER_CRITICAL(&gMux);
    gCmd = gJob.nextCycle();
    portEXIT_CRITICAL(&gMux);
    carrera::buildCycle(gCmd, true, gIdleCounter++, gWords);
  }
  if (gCmd.trackOn) {
    setIdle(true);
    sendWord(gWords[gSlot]);
  } else {
    setIdle(false);
  }
  gSlot = static_cast<uint8_t>((gSlot + 1) % carrera::kSlotsPerCycle);
}

}  // namespace

void begin() {
  rmt_config_t config = RMT_DEFAULT_CONFIG_TX(static_cast<gpio_num_t>(cfg::kPinTrack), kChannel);
  config.clk_div = 80;  // 80 MHz APB => 1 us per tick
  config.tx_config.carrier_en = false;
  config.tx_config.loop_en = false;
  config.tx_config.idle_output_en = true;
  config.tx_config.idle_level = RMT_IDLE_LEVEL_LOW;
  rmt_config(&config);
  rmt_driver_install(kChannel, 0, 0);
  gLineHigh = false;

  esp_timer_create_args_t args = {};
  args.callback = &onWordTimer;
  args.dispatch_method = ESP_TIMER_TASK;
  args.name = "track";
  esp_timer_create(&args, &gTimer);
}

void powerOn() {
  if (gPowered) return;
  setIdle(false);
  gSlot = 0;
  gPowered = true;
  esp_timer_start_periodic(gTimer, carrera::kWordPeriodUs);
}

void powerOff() {
  if (!gPowered) return;
  esp_timer_stop(gTimer);
  delay(2);  // let a running callback finish
  rmt_wait_tx_done(kChannel, pdMS_TO_TICKS(5));
  setIdle(false);
  gPowered = false;
}

void startJob(const carrera::ProgramSettings& settings) {
  portENTER_CRITICAL(&gMux);
  gJob.start(settings);
  portEXIT_CRITICAL(&gMux);
}

void cancelJob() {
  portENTER_CRITICAL(&gMux);
  gJob.cancel();
  portEXIT_CRITICAL(&gMux);
}

bool jobRunning() {
  portENTER_CRITICAL(&gMux);
  const bool r = gJob.running();
  portEXIT_CRITICAL(&gMux);
  return r;
}

uint8_t jobProgress() {
  portENTER_CRITICAL(&gMux);
  const uint8_t p = gJob.progressPercent();
  portEXIT_CRITICAL(&gMux);
  return p;
}

}  // namespace track
