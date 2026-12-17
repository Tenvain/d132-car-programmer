/// @file track_driver.h
/// Generates the Carrera data stream on the contact strips.
///
/// A timer fires every 7.5 ms and hands the next word to the ESP32's RMT
/// peripheral, which switches the gate of the IRLZ44N with exact 50 us half
/// bits. What is sent comes from a carrera::ProgrammingJob (see
/// lib/CarreraProtocol).
///
/// The contacts only get voltage together with valid data, never plain DC:
/// the MT3608 runs all the time, but the IRLZ44N with its gate pull-down keeps
/// the contacts off until powerOn() and after powerOff().
#pragma once

#include "carrera_protocol.h"

namespace track {

/// Sets up the RMT channel on cfg::kPinTrack (output low = contacts off) and
/// the 7.5 ms timer. Call once in setup(), before anything else touches the pin.
void begin();

/// Starts the word stream; the contacts are powered from the first word on.
/// Does nothing if the stream is already running.
void powerOn();

/// Stops the word stream after the current word and switches the contacts off.
void powerOff();

/// Plans a new programming job (see carrera::ProgrammingJob::start()).
/// Call it before powerOn() so the very first cycle is already part of the job.
void startJob(const carrera::ProgramSettings& settings);

/// Stops the current job; the stream keeps sending idle cycles until powerOff().
void cancelJob();

/// True while the current job still has cycles to send.
bool jobRunning();

/// Progress of the current job in percent (0..100).
uint8_t jobProgress();

}  // namespace track
