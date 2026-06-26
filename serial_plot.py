import argparse
import time
from collections import deque

import serial
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation


RAW_KEYS = [f"raw{i}" for i in range(9)]
OTHER_KEYS = ["X", "Y", "Z", "Rx", "Ry", "Rz", "btn", "hid"]
ALL_KEYS = RAW_KEYS + OTHER_KEYS


def parse_line(line: str):
    """
    Parse lines of the form:
        >raw0:-5.19
        >X:0.00
        >btn:0
    """
    line = line.strip()

    if not line.startswith(">") or ":" not in line:
        return None, None

    line = line[1:]
    key, value = line.split(":", 1)

    try:
        value = float(value)
    except ValueError:
        return None, None

    return key, value


def setup_axis(ax, title):
    ax.set_title(title)
    ax.set_xlabel("Sample")
    ax.set_ylabel("Value")
    ax.grid(True)


def main():
    parser = argparse.ArgumentParser(
        description="Live serial plotter with raw values in a separate diagram."
    )
    parser.add_argument(
        "--port",
        required=True,
        help="Serial port, e.g. COM3, /dev/ttyUSB0, /dev/ttyACM0"
    )
    parser.add_argument(
        "--baud",
        type=int,
        default=115200,
        help="Baud rate"
    )
    parser.add_argument(
        "--window",
        type=int,
        default=300,
        help="Number of samples shown"
    )
    args = parser.parse_args()

    ser = serial.Serial(args.port, args.baud, timeout=0.05)
    time.sleep(2.0)

    latest = {key: 0.0 for key in ALL_KEYS}
    data = {key: deque(maxlen=args.window) for key in ALL_KEYS}
    xs = deque(maxlen=args.window)

    sample_index = 0

    fig, (ax_other, ax_raw) = plt.subplots(
        2,
        1,
        sharex=True,
        figsize=(12, 8)
    )

    setup_axis(ax_other, "Other Values")
    setup_axis(ax_raw, "Raw Values")

    other_lines = {}
    raw_lines = {}

    for key in OTHER_KEYS:
        (line_obj,) = ax_other.plot([], [], label=key)
        other_lines[key] = line_obj

    for key in RAW_KEYS:
        (line_obj,) = ax_raw.plot([], [], label=key)
        raw_lines[key] = line_obj

    ax_other.legend(loc="upper left", ncols=4)
    ax_raw.legend(loc="upper left", ncols=3)

    def autoscale_axis(ax, keys):
        values = [v for key in keys for v in data[key]]

        if not values:
            return

        ymin = min(values)
        ymax = max(values)

        if ymin == ymax:
            ymin -= 1
            ymax += 1

        margin = 0.1 * (ymax - ymin)
        ax.set_ylim(ymin - margin, ymax + margin)

    def update(_frame):
        nonlocal sample_index

        while ser.in_waiting:
            raw = ser.readline().decode("utf-8", errors="ignore")
            key, value = parse_line(raw)

            if key in latest:
                latest[key] = value

                # One full frame is complete when hid arrives.
                if key == "hid":
                    xs.append(sample_index)

                    for k in ALL_KEYS:
                        data[k].append(latest[k])

                    sample_index += 1

        if not xs:
            return list(other_lines.values()) + list(raw_lines.values())

        x_values = list(xs)

        for key, line_obj in other_lines.items():
            line_obj.set_data(x_values, list(data[key]))

        for key, line_obj in raw_lines.items():
            line_obj.set_data(x_values, list(data[key]))

        xmin = min(x_values)
        xmax = max(x_values) if len(x_values) > 1 else xmin + 1

        ax_other.set_xlim(xmin, xmax)
        ax_raw.set_xlim(xmin, xmax)

        autoscale_axis(ax_other, OTHER_KEYS)
        autoscale_axis(ax_raw, RAW_KEYS)

        return list(other_lines.values()) + list(raw_lines.values())

    ani = FuncAnimation(fig, update, interval=30, blit=False)

    try:
        plt.tight_layout()
        plt.show()
    finally:
        ser.close()


if __name__ == "__main__":
    main()
