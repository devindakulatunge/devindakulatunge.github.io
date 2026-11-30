"""Generate the command diagram and calculated PWM figure used in the guide."""

from pathlib import Path
from html import escape

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parents[1] / "images"
OUT.mkdir(parents=True, exist_ok=True)

parts = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1060" viewBox="0 0 1200 1060" role="img" aria-labelledby="title desc">
<title id="title">How a command reaches the piezo</title>
<desc id="desc">The phone writes a Bluetooth byte. BTstack calls a write callback, which updates the requested frequency. USB can update the same setting. The main loop sets the hardware PWM, whose GP15 output drives the piezo through a resistor.</desc>
<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8" fill="none" stroke="#b52a3c" stroke-width="2"/></marker></defs>
<rect width="1200" height="1060" rx="20" fill="#f5f6f8"/>
<style>text{font-family:DejaVu Sans,Arial,sans-serif;fill:#192333}.title{font-size:32px;font-weight:700}.head{font-size:23px;font-weight:700}.body{font-size:18px}.small{font-size:16px;fill:#526173}.box{fill:white;stroke:#c5cfda;stroke-width:2}.arrow{fill:none;stroke:#b52a3c;stroke-width:3;marker-end:url(#arrow)}</style>
<text x="52" y="66" class="title">One command, two independent kinds of work</text>
<text x="52" y="102" class="body">Bluetooth carries a setting. Hardware PWM generates the waveform.</text>
<rect x="350" y="145" width="795" height="755" rx="24" fill="#e8edf2" stroke="#b8c5d0" stroke-width="2"/>
<text x="383" y="184" class="head">Pico 2 W</text>
''']

def box(x, y, w, h, title, lines):
    parts.append(f'<rect class="box" x="{x}" y="{y}" width="{w}" height="{h}" rx="12"/>')
    parts.append(f'<text x="{x+22}" y="{y+35}" class="head">{escape(title)}</text>')
    for i, line in enumerate(lines):
        parts.append(f'<text x="{x+22}" y="{y+66+i*26}" class="body">{escape(line)}</text>')

def arrow(path):
    parts.append(f'<path class="arrow" d="{path}"/>')

box(52, 220, 245, 132, "Phone / LightBlue", ["Write one byte:", "h, l or s"])
box(390, 220, 325, 132, "CYW43 + BTstack", ["Receive the BLE write", "Background processing"])
box(775, 220, 325, 132, "Write callback", ["Check the message", "Record the setting"])
box(775, 425, 325, 118, "Requested frequency", ["2000, 1000 or 0 Hz"])
box(52, 425, 245, 132, "Laptop / USB", ["Same tone commands", "r resets the counter"])
box(390, 425, 325, 160, "Main loop", ["Read USB; apply setting", "Check elapsed time", "Sleep for 10 ms"])
box(390, 695, 325, 148, "PWM peripheral", ["Counter clock: 1 MHz", "Wrap + compare level", "Keeps running in hardware"])
box(775, 695, 325, 148, "GP15 output", ["Header physical pin 20", "470 ohm series resistor", "Voltage drives the piezo"])
box(775, 940, 325, 82, "Piezo disc", ["Other lead goes to GND"])
arrow("M297 286 H390")
arrow("M715 286 H775")
arrow("M938 352 V425")
arrow("M775 484 H715")
arrow("M297 484 H390")
arrow("M552 585 V695")
arrow("M715 769 H775")
arrow("M938 843 V940")
parts.append('<text x="393" y="636" class="small">set_tone() writes the PWM registers</text>')
parts.append('<text x="53" y="955" class="body">The software counter prints</text><text x="53" y="983" class="body">about once per second.</text><text x="53" y="1011" class="small">Its schedule is separate from the tone.</text></svg>')
(OUT / "command-flow.svg").write_text("\n".join(parts))

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12, "svg.fonttype": "none"})
fig, axes = plt.subplots(3, 1, figsize=(12, 8), sharex=True, constrained_layout=True)
fig.patch.set_facecolor("#f5f6f8")
t = np.linspace(0, 0.002, 4001)
for ax, freq, title in zip(axes, [1000, 2000, 0], [
    "l: 1000 Hz / TOP = 999 / level = 500",
    "h: 2000 Hz / TOP = 499 / level = 250",
    "s: muted / level = 0",
]):
    wave = np.zeros_like(t) if freq == 0 else np.where((t * freq) % 1 < 0.5, 3.3, 0)
    ax.step(t * 1000, wave, where="post", color="#b52a3c", linewidth=2.2)
    ax.set_facecolor("white")
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold", pad=10)
    ax.set_ylim(-0.4, 4.1)
    ax.set_yticks([0, 3.3], ["0 V", "3.3 V"])
    ax.grid(axis="x", color="#d8dfe6", alpha=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlim(0, 2)
for ax, end, label in [(axes[0], 1.0, "1 ms period"), (axes[1], 0.5, "0.5 ms period")]:
    ax.annotate("", xy=(end, 3.8), xytext=(0, 3.8),
                arrowprops={"arrowstyle": "<->", "color": "#526173"})
    ax.text(end / 2, 4.0, label, ha="center", va="bottom", color="#526173", fontsize=10)
    ax.set_ylim(-0.4, 4.65)
axes[-1].set_xlabel("Time (milliseconds)")
fig.suptitle("Calculated GPIO waveforms at a 1 MHz PWM counter clock", fontsize=17, fontweight="bold")
fig.savefig(OUT / "pwm-timing.svg")
fig.savefig(OUT / "pwm-timing.png", dpi=140)
print(OUT / "command-flow.svg")
print(OUT / "pwm-timing.svg")
