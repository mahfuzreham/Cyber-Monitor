# ResellNom Cyber Monitor V2

A Windows 11 desktop dashboard for local PC telemetry and network diagnostics, built with Python, Tkinter and psutil.

## Download and install on Windows PC (recommended)

You can download the ready-to-run Windows EXE from GitHub without installing Python.

1. Open the repository's **Actions** page: https://github.com/mahfuzreham/Cyber-Monitor/actions
2. Select **Build Windows EXE** from the workflow list.
3. If there is no completed successful run, click **Run workflow**, keep the branch as `main`, and click the green **Run workflow** button.
4. Open the latest workflow run and wait until it shows a green check mark / **Success**.
5. Scroll to **Artifacts** at the bottom of the run summary.
6. Download **ResellNom-Cyber-Monitor-V2-Windows-x64**. GitHub downloads it as a ZIP file.
7. Right-click the ZIP file and choose **Extract All**.
8. Open the extracted folder and double-click `ResellNom-Cyber-Monitor-V2.exe`.

**Important:**
- Download the artifact from a successful run only. A failed or in-progress run does not provide a usable EXE.
- GitHub Actions artifacts are retained for 30 days. If the artifact expires, run the workflow again.
- Windows SmartScreen may show a warning because this is an independently built application. Only run software you downloaded from this repository and trust.
- Some hardware/storage readings may require running the app as Administrator.

## Build the Windows EXE yourself

1. Install Python 3.10+ for Windows from https://www.python.org/downloads/windows/
2. During setup, enable **Add Python to PATH**.
3. Download this repository using **Code → Download ZIP**, then extract it, or clone it with Git:
   `git clone https://github.com/mahfuzreham/Cyber-Monitor.git`
4. Open the extracted/cloned project folder.
5. Double-click `BUILD-EXE.bat`.
6. The executable will be created at `dist/ResellNom-Cyber-Monitor-V2.exe`.

The build script installs the required Python packages; an internet connection is required for the first build.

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
├── .github/workflows/build-windows.yml
├── resellnom_cyber_monitor_v2.pyw
├── BUILD-EXE.bat
├── requirements.txt
└── README.md
```

## License

MIT License. See [LICENSE](LICENSE).
