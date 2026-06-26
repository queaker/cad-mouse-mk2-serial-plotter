# Serial Plotter

A small Python tool for live visualization of structured serial data.

The script reads values from a serial port in the following format:

```text
>raw0:-5.19
>raw1:-5.84
>raw2:5.71
>raw3:-2.86
>raw4:5.19
>raw5:6.23
>raw6:6.75
>raw7:0.13
>raw8:5.97
>X:0.00
>Y:0.00
>Z:0.00
>Rx:0.00
>Ry:0.00
>Rz:0.00
>btn:0
>hid:0
```

It displays the incoming data in two live diagrams:

* The upper diagram shows the processed values: `X`, `Y`, `Z`, `Rx`, `Ry`, `Rz`, `btn`, and `hid`
* The lower diagram shows the raw sensor values: `raw0` to `raw8`

The plot updates continuously while data is received.

## Features

* Live plotting from a serial port
* Rolling window of recent samples
* Separate diagrams for raw and processed values
* Automatic axis scaling
* Simple `>key:value` serial protocol
* Works with Arduino, Raspberry Pi Pico, ESP32, Teensy, and similar boards

## Requirements

* Python 3.8 or newer
* `pyserial`
* `matplotlib`

Install the required packages with:

```bash
pip install pyserial matplotlib
```

## Usage

Run the script with the serial port of your device:

```bash
python serial_plot.py --port /dev/ttyUSB0 --baud 115200
```

On Linux, common ports are:

```bash
/dev/ttyUSB0
/dev/ttyACM0
```

On macOS, ports usually look like:

```bash
/dev/tty.usbmodemXXXX
/dev/tty.usbserialXXXX
```

On Windows, use a COM port:

```bash
python serial_plot.py --port COM3 --baud 115200
```

## Command Line Options

### `--port`

The serial port to read from.

This option is required.

Example:

```bash
python serial_plot.py --port /dev/ttyUSB0
```

### `--baud`

The baud rate of the serial connection.

Default:

```text
115200
```

Example:

```bash
python serial_plot.py --port /dev/ttyUSB0 --baud 9600
```

### `--window`

The number of samples shown in the rolling plot window.

Default:

```text
300
```

Example:

```bash
python serial_plot.py --port /dev/ttyUSB0 --window 500
```

## Serial Data Format

Each line sent over the serial connection must use this format:

```text
>name:value
```

Examples:

```text
>raw0:-5.19
>X:0.00
>btn:1
```

The value must be numeric.

The script expects one complete frame to contain these values:

```text
raw0
raw1
raw2
raw3
raw4
raw5
raw6
raw7
raw8
X
Y
Z
Rx
Ry
Rz
btn
hid
```

The `hid` value is used as the end-of-frame marker. When a `hid` line is received, the current values are appended as one complete sample to the plot.

## Example Arduino Output

A microcontroller can send data like this:

```cpp
Serial.println(">raw0:-5.19");
Serial.println(">raw1:-5.84");
Serial.println(">raw2:5.71");
Serial.println(">raw3:-2.86");
Serial.println(">raw4:5.19");
Serial.println(">raw5:6.23");
Serial.println(">raw6:6.75");
Serial.println(">raw7:0.13");
Serial.println(">raw8:5.97");
Serial.println(">X:0.00");
Serial.println(">Y:0.00");
Serial.println(">Z:0.00");
Serial.println(">Rx:0.00");
Serial.println(">Ry:0.00");
Serial.println(">Rz:0.00");
Serial.println(">btn:0");
Serial.println(">hid:0");
```

In a real project, the values would usually come from sensors, calculations, or HID state.

## Troubleshooting

### Permission denied on Linux

If you get a permission error when opening the serial port, add your user to the `dialout` group:

```bash
sudo usermod -a -G dialout $USER
```

Then log out and log back in.

### No plot updates

Check that:

* The correct serial port is selected
* The baud rate matches the microcontroller firmware
* The serial output uses the `>key:value` format
* Each frame includes a `hid` line
* The values are numeric

### Port already in use

Close other programs that may be using the serial port, such as:

* Arduino Serial Monitor
* PlatformIO monitor
* PuTTY
* screen
* minicom

## License

This project is licensed under the MIT License.

```text
MIT License

Copyright (c) 2026 Sebastian Porombka

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the “Software”), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED “AS IS”, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

