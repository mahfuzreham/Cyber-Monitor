# ResellNom Cyber Monitor V2

A Windows 11 desktop dashboard for local PC telemetry and network diagnostics, built with Python, Tkinter and psutil.

## Features

- Live CPU and RAM utilization
- Aggregate network upload/download throughput with live graph
- Network adapter state, link speed, MTU and IPv4 addresses
- Wi-Fi SSID, connection state, signal, radio type, channel and RX/TX link rates using Windows `netsh`
- Windows OS, hardware and volume inventory
- Storage reliability counters: health, temperature, wear, power-on hours and read/write errors where exposed
- Optional hardware sensor integration through LibreHardwareMonitor's WMI provider
- Continuous ping monitor for a host/IP
- Local IPv4 /24 ICMP ping sweep

## Build the Windows EXE

1. Install Python 3.10+ for Windows from https://www.python.org/downloads/windows/
2. During setup, enable **Add Python to PATH**.
3. Extract or clone this repository.
4. Run `BUILD-EXE.bat`.
5. The executable will be created at `dist/ResellNom-Cyber-Monitor-V2.exe`.

The build script installs `psutil` and `PyInstaller`; an internet connection is required for the first build.

## Optional CPU/GPU temperature and fan RPM

Standard Windows APIs do not expose every sensor. Install and run [LibreHardwareMonitor](https://github.com/LibreHardwareMonitor/LibreHardwareMonitor) with Administrator rights and enable its WMI interface. Then use **HARDWARE / SENSORS → REFRESH SENSOR DATA**. Results depend on hardware and driver support.

## SSD / NVMe health limitations

Storage Reliability counters depend on firmware, storage controller, RAID/USB bridge and Windows driver. Blank values do not prove a disk is healthy or unhealthy. Use the drive manufacturer's diagnostic utility for complete vendor SMART/NVMe logs.

## Network scope and privacy

- Network throughput is calculated from local adapter byte counters.
- The app does not inspect packet contents, collect passwords, perform remote access, or bypass security controls.
- LAN discovery uses ICMP ping only; devices that block ping may not appear.
- Run scans only on networks you own or are authorized to administer.
- Some storage readings may require Administrator rights.

## Project structure

```
.
├── resellnom_cyber_monitor_v2.pyw
├── BUILD-EXE.bat
├── requirements.txt
└── README.md
```

## License

MIT License. See [LICENSE](LICENSE).
