# Audio Input Monitor

A simple Python script to monitor all available audio input devices and detect which ones have an active signal.

## Description

This tool scans your system for audio input devices (like microphones, line-in, etc.), listens to them for a specified duration, and reports which ones are receiving an audio signal above a defined noise threshold. It's useful for quickly identifying which input is "live" without having to check system settings manually.

The script uses multithreading to monitor all compatible devices simultaneously.

## Features

- Lists all available audio input devices.
- Monitors multiple devices at the same time.
- Detects active audio signals based on their RMS (Root Mean Square) volume.
- Reports the maximum signal level and activity percentage for each device.
- Gracefully handles incompatible devices and reports errors.
- Customizable monitoring duration.

## Requirements

- Python 3.x
- `sounddevice` library
- `numpy` library

## Installation

1. Clone this repository or download the script.

2. Install the required Python libraries using pip:
   
   ```bash
   pip install sounddevice numpy
   ```

## Usage

Run the script from your terminal.

```bash
python audio_monitor.py
```

By default, the script will monitor for 4 seconds. You can specify a different duration when prompted.

### How it works:

1. When you run the script, it will first list all available audio input devices.
2. It will then ask for the monitoring duration (press Enter to use the default of 4 seconds).
3. The script will test each device for compatibility and begin monitoring all compatible devices in parallel.
4. After the monitoring period is over, it will print a summary report, clearly separating devices into three categories:
   - **ACTIVE DEVICES:** Devices that detected an audio signal.
   - **INACTIVE DEVICES:** Devices that were monitored but detected no signal.
   - **ERROR DEVICES:** Devices that could not be monitored due to an error.

## Example Output

```
Audio Input Monitor
Detects input devices with an active signal

================================================================================
DISPOSITIVOS DE ENTRADA DE AUDIO DISPONIBLES
================================================================================
   1. [ 1] Microphone (Realtek(R) Audio)
       Canales: 2, SR: 48000Hz
   2. [ 5] Line In (Realtek(R) Audio)
       Canales: 2, SR: 48000Hz
   3. [ 8] Stereo Mix (Realtek(R) Audio)
       Canales: 2, SR: 48000Hz

================================================================================
MONITORING AUDIO ACTIVITY (5 seconds)
Threshold: 0.0010
================================================================================
[1] Microphone (Realtek(R) Audio) - Compatible (44100Hz)
[5] Line In (Realtek(R) Audio) - Compatible (44100Hz)
[8] Stereo Mix (Realtek(R) Audio) - Compatible (44100Hz)

Starting monitoring of 3 devices...
Monitoring... 1s remaining

Monitoring completed - 21:30:05

================================================================================
ACTIVITY RESULTS
================================================================================

DEVICES WITH ACTIVE SIGNAL (1):
--------------------------------------------------------------------------------
[ 5] Line In (Realtek(R) Audio)
     Max Level: 0.1234
     Activity: 85.7% (180/210 samples)
     Sample Rate: 44100Hz


DEVICES WITH NO SIGNAL (2):
--------------------------------------------------------------------------------
[ 1] Microphone (Realtek(R) Audio) - Sample Rate: 44100Hz
[ 8] Stereo Mix (Realtek(R) Audio) - Sample Rate: 44100Hz

================================================================================
SUMMARY:
  Active devices: 1
  Inactive devices: 2
  Error devices: 0
  Total monitored: 3
================================================================================
```
