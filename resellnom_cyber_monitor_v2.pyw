import os, sys, time, json, socket, platform, subprocess, threading, re, ipaddress
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
import psutil

APP = "RESELLNOM // CYBER MONITOR V2"
BG="#080d14"; PANEL="#101a26"; PANEL2="#0c1420"; GREEN="#39ff88"; CYAN="#39d9ff"
MUTED="#8ba3b8"; WHITE="#e8f1f8"; YELLOW="#ffd166"

def run_ps(command, timeout=18):
    try:
        p=subprocess.run(["powershell.exe","-NoProfile","-ExecutionPolicy","Bypass","-Command",command],
            capture_output=True,text=True,timeout=timeout,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        return p.stdout.strip()
    except Exception: return ""

def rate(n):
    n=float(n)
    for u in ("B/s","KB/s","MB/s","GB/s"):
        if n<1024 or u=="GB/s": return f"{n:.1f} {u}"
        n/=1024

def size_text(n):
    n=float(n)
    for u in ("B","KB","MB","GB","TB"):
        if n<1024 or u=="TB": return f"{n:.1f} {u}"
        n/=1024

def wifi_info():
    d={"SSID":"—","State":"—","Signal":"—","Radio type":"—","Channel":"—","Receive rate (Mbps)":"—","Transmit rate (Mbps)":"—"}
    try:
        p=subprocess.run(["netsh","wlan","show","interfaces"],capture_output=True,text=True,encoding="utf-8",errors="ignore",
                         timeout=6,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        for line in p.stdout.splitlines():
            if ":" in line:
                k,v=line.strip().split(":",1); k=k.strip()
                if k in d: d[k]=v.strip()
    except Exception: pass
    return d

def get_smart():
    cmd=r"""
    $ErrorActionPreference='SilentlyContinue'
    $out=@()
    Get-PhysicalDisk | ForEach-Object {
      $d=$_; $r=$d | Get-StorageReliabilityCounter
      $out += [PSCustomObject]@{
        Name=$d.FriendlyName; Media=[string]$d.MediaType; Health=[string]$d.HealthStatus
        Status=($d.OperationalStatus -join ','); SizeGB=[math]::Round($d.Size/1GB,1)
        Temperature=$r.Temperature; Wear=$r.Wear; PowerOnHours=$r.PowerOnHours
        ReadErrors=$r.ReadErrorsTotal; WriteErrors=$r.WriteErrorsTotal
      }
    }
    $out | ConvertTo-Json -Depth 4 -Compress
    """
    raw=run_ps(cmd,25)
    try:
        d=json.loads(raw) if raw else []
        return d if isinstance(d,list) else ([d] if d else [])
    except Exception: return []

def sensor_data():
    # Optional LibreHardwareMonitor WMI provider. Install/run separately to expose hardware sensors.
    cmd=r"""
    $ErrorActionPreference='SilentlyContinue'
    Get-CimInstance -Namespace root/LibreHardwareMonitor -ClassName Sensor |
      Select-Object Name,SensorType,Value,Identifier | ConvertTo-Json -Compress
    """
    raw=run_ps(cmd,10)
    try:
        d=json.loads(raw) if raw else []
        return d if isinstance(d,list) else ([d] if d else [])
    except Exception: return []

class CyberMonitor(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP); self.geometry("1340x870"); self.minsize(1080,700); self.configure(bg=BG)
        self.running=True; self.last_net=psutil.net_io_counters(); self.last_time=time.time()
        self.down=0; self.up=0; self.dhist=[0]*90; self.uhist=[0]*90
        self.ping_running=False; self.ping_stop=False; self.scan_running=False
        self._style(); self._build()
        self.protocol("WM_DELETE_WINDOW",self.close)
        psutil.cpu_percent(interval=None)
        self.after(500,self.tick); self.after(1500,self.refresh_wifi)
        self.after(2200,self.refresh_smart); self.after(2800,self.refresh_sensors)

    def _style(self):
        s=ttk.Style(self)
        try:s.theme_use("clam")
        except:pass
        s.configure("TNotebook",background=BG,borderwidth=0)
        s.configure("TNotebook.Tab",background=PANEL,foreground=CYAN,padding=(14,8))
        s.map("TNotebook.Tab",background=[("selected","#183047")],foreground=[("selected",GREEN)])
        s.configure("Treeview",background=PANEL2,fieldbackground=PANEL2,foreground=WHITE,rowheight=25)
        s.configure("Treeview.Heading",background="#172638",foreground=CYAN)
        s.configure("TButton",background="#173047",foreground=GREEN,padding=7)

    def card(self,parent,title,value="—",accent=GREEN):
        f=tk.Frame(parent,bg=PANEL,highlightbackground="#1d3549",highlightthickness=1)
        tk.Label(f,text=title.upper(),bg=PANEL,fg=MUTED,font=("Consolas",9,"bold")).pack(anchor="w",padx=12,pady=(9,1))
        v=tk.Label(f,text=value,bg=PANEL,fg=accent,font=("Consolas",19,"bold")); v.pack(anchor="w",padx=12,pady=(0,9))
        return f,v

    def _build(self):
        h=tk.Frame(self,bg=BG); h.pack(fill="x",padx=18,pady=(13,8))
        tk.Label(h,text="RESELLNOM",bg=BG,fg=GREEN,font=("Consolas",12,"bold")).pack(side="left")
        tk.Label(h,text=" // CYBER MONITOR V2",bg=BG,fg=CYAN,font=("Consolas",19,"bold")).pack(side="left")
        self.clock=tk.Label(h,text="",bg=BG,fg=MUTED,font=("Consolas",10)); self.clock.pack(side="right")
        tk.Label(self,text="● LOCAL SYSTEM ONLINE  |  LIVE TELEMETRY  |  NO REMOTE ACCESS",
            bg="#10251f",fg=GREEN,anchor="w",font=("Consolas",9,"bold"),padx=12,pady=7).pack(fill="x",padx=18,pady=(0,10))
        row=tk.Frame(self,bg=BG); row.pack(fill="x",padx=18)
        cards=[]
        for title,color in [("CPU Load",GREEN),("RAM Usage",CYAN),("Download",GREEN),("Upload",CYAN)]:
            f,v=self.card(row,title,"0%",color); f.pack(side="left",fill="x",expand=True,padx=(0,8)); cards.append(v)
        self.cpu,self.ram,self.dl,self.ul=cards
        self.tabs=ttk.Notebook(self); self.tabs.pack(fill="both",expand=True,padx=18,pady=12)
        self.pages={}
        for key,label in [("overview","OVERVIEW"),("network","NETWORK"),("wifi","WI-FI"),("hardware","HARDWARE / SENSORS"),("ssd","SSD / NVMe SMART"),("ping","PING / LAN DISCOVERY")]:
            f=tk.Frame(self.tabs,bg=BG); self.pages[key]=f; self.tabs.add(f,text=label)
        self.make_overview(); self.make_network(); self.make_wifi(); self.make_hardware(); self.make_ssd(); self.make_ping()
        foot=tk.Frame(self,bg=BG); foot.pack(fill="x",padx=18,pady=(0,10))
        tk.Label(foot,text="LOCAL DIAGNOSTICS ONLY • NO PACKET CONTENT CAPTURE • NO PASSWORD COLLECTION",
                 bg=BG,fg="#5f788c",font=("Consolas",8)).pack(side="left")
        tk.Label(foot,text="Windows 11",bg=BG,fg=MUTED,font=("Consolas",8)).pack(side="right")

    def make_overview(self):
        f=self.pages["overview"]
        tk.Label(f,text="LIVE SYSTEM TELEMETRY",bg=BG,fg=CYAN,font=("Consolas",12,"bold")).pack(anchor="w",padx=14,pady=12)
        self.over=tk.Text(f,bg=PANEL2,fg=WHITE,relief="flat",font=("Consolas",10),padx=12,pady=12)
        self.over.pack(fill="both",expand=True,padx=14,pady=(0,14))

    def make_network(self):
        f=self.pages["network"]
        tk.Label(f,text="NETWORK THROUGHPUT & ADAPTERS",bg=BG,fg=CYAN,font=("Consolas",12,"bold")).pack(anchor="w",padx=14,pady=12)
        self.graph=tk.Canvas(f,bg=PANEL2,height=270,highlightthickness=1,highlightbackground="#1d3549"); self.graph.pack(fill="x",padx=14)
        tk.Label(f,text="GREEN = DOWNLOAD     CYAN = UPLOAD",bg=BG,fg=MUTED,font=("Consolas",9)).pack(anchor="w",padx=16,pady=6)
        self.nettext=tk.Text(f,bg=PANEL2,fg=WHITE,relief="flat",font=("Consolas",10),height=10); self.nettext.pack(fill="both",expand=True,padx=14,pady=8)

    def make_wifi(self):
        f=self.pages["wifi"]
        tk.Label(f,text="WIRELESS INTERFACE STATUS",bg=BG,fg=CYAN,font=("Consolas",12,"bold")).pack(anchor="w",padx=14,pady=12)
        self.wifitext=tk.Text(f,bg=PANEL2,fg=GREEN,relief="flat",font=("Consolas",12),padx=14,pady=14); self.wifitext.pack(fill="both",expand=True,padx=14,pady=8)
        ttk.Button(f,text="REFRESH WI-FI",command=self.refresh_wifi).pack(anchor="w",padx=14,pady=8)
        tk.Label(f,text="Values are read from Windows netsh; signal and PHY link rate depend on adapter/driver support.",bg=BG,fg=MUTED).pack(anchor="w",padx=14)

    def make_hardware(self):
        f=self.pages["hardware"]
        tk.Label(f,text="HARDWARE INVENTORY & SENSOR TELEMETRY",bg=BG,fg=CYAN,font=("Consolas",12,"bold")).pack(anchor="w",padx=14,pady=12)
        self.hw=tk.Text(f,bg=PANEL2,fg=WHITE,relief="flat",font=("Consolas",10),padx=14,pady=12); self.hw.pack(fill="both",expand=True,padx=14,pady=8)
        ttk.Button(f,text="REFRESH SENSOR DATA",command=self.refresh_sensors).pack(anchor="w",padx=14,pady=6)
        tk.Label(f,text="CPU/GPU temperatures and fan RPM require a compatible hardware sensor provider. Unsupported sensors remain blank.",bg=BG,fg=YELLOW,wraplength=1000).pack(anchor="w",padx=14,pady=5)

    def make_ssd(self):
        f=self.pages["ssd"]
        top=tk.Frame(f,bg=BG); top.pack(fill="x",padx=14,pady=12)
        tk.Label(top,text="STORAGE RELIABILITY / SMART COUNTERS",bg=BG,fg=CYAN,font=("Consolas",12,"bold")).pack(side="left")
        ttk.Button(top,text="SCAN STORAGE",command=self.refresh_smart).pack(side="right")
        cols=("name","media","health","temp","wear","hours","readerr","writeerr","size","status")
        self.smart=ttk.Treeview(f,columns=cols,show="headings")
        heads=["DEVICE","MEDIA","HEALTH","TEMP °C","WEAR %","POWER HRS","READ ERR","WRITE ERR","SIZE GB","STATUS"]
        widths=[180,70,80,70,70,90,80,80,75,130]
        for c,hd,w in zip(cols,heads,widths):self.smart.heading(c,text=hd);self.smart.column(c,width=w)
        self.smart.pack(fill="both",expand=True,padx=14,pady=8)
        self.smartnote=tk.Label(f,text="SMART fields depend on storage controller, NVMe/SATA driver and firmware. Blank values are inconclusive.",bg=BG,fg=MUTED,wraplength=1000)
        self.smartnote.pack(anchor="w",padx=14,pady=8)

    def make_ping(self):
        f=self.pages["ping"]
        top=tk.Frame(f,bg=BG); top.pack(fill="x",padx=14,pady=12)
        tk.Label(top,text="HOST / IP",bg=BG,fg=MUTED).pack(side="left")
        self.host=tk.StringVar(value="1.1.1.1")
        ttk.Entry(top,textvariable=self.host,width=22).pack(side="left",padx=6)
        self.pingbtn=ttk.Button(top,text="START PING",command=self.start_ping);self.pingbtn.pack(side="left",padx=4)
        ttk.Button(top,text="STOP",command=self.stop_ping).pack(side="left",padx=4)
        ttk.Separator(f).pack(fill="x",padx=14,pady=8)
        tk.Label(f,text="LOCAL LAN DEVICE DISCOVERY (ICMP ping sweep of detected local IPv4 /24)",bg=BG,fg=CYAN,font=("Consolas",10,"bold")).pack(anchor="w",padx=14,pady=6)
        ttk.Button(f,text="SCAN LOCAL /24",command=self.scan_lan).pack(anchor="w",padx=14,pady=4)
        self.pingstatus=tk.StringVar(value="Ping monitor idle.")
        tk.Label(f,textvariable=self.pingstatus,bg=BG,fg=GREEN,font=("Consolas",10)).pack(anchor="w",padx=14,pady=5)
        self.pinglog=tk.Text(f,bg=PANEL2,fg=WHITE,relief="flat",font=("Consolas",10));self.pinglog.pack(fill="both",expand=True,padx=14,pady=8)

    def set_text(self,w,s):
        w.delete("1.0","end");w.insert("1.0",s)

    def tick(self):
        if not self.running:return
        try:
            cpu=psutil.cpu_percent(interval=None); ram=psutil.virtual_memory()
            now=time.time(); n=psutil.net_io_counters(); dt=max(now-self.last_time,.001)
            self.down=max(0,(n.bytes_recv-self.last_net.bytes_recv)/dt);self.up=max(0,(n.bytes_sent-self.last_net.bytes_sent)/dt)
            self.last_net=n;self.last_time=now
            self.cpu.config(text=f"{cpu:.0f}%");self.ram.config(text=f"{ram.percent:.0f}%")
            self.dl.config(text=rate(self.down));self.ul.config(text=rate(self.up))
            self.dhist=(self.dhist+[self.down])[-90:];self.uhist=(self.uhist+[self.up])[-90:]
            self.draw_graph();self.clock.config(text=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            self.update_overview(cpu,ram);self.update_net()
        except Exception:pass
        self.after(1000,self.tick)

    def draw_graph(self):
        c=self.graph;c.delete("all");w=max(c.winfo_width(),400);h=max(c.winfo_height(),180)
        scale=max(max(self.dhist),max(self.uhist),1024)
        for i in range(5):
            y=15+i*(h-30)/4;c.create_line(28,y,w-10,y,fill="#203449")
        for data,color in ((self.dhist,GREEN),(self.uhist,CYAN)):
            pts=[]
            for i,v in enumerate(data):pts += [28+i*(w-42)/89,h-15-(v/scale)*(h-35)]
            if len(pts)>3:c.create_line(*pts,fill=color,width=2,smooth=True)
        c.create_text(8,8,anchor="nw",text=f"MAX {rate(scale)}",fill=MUTED,font=("Consolas",8))

    def update_overview(self,cpu,ram):
        ips=[]
        for name,entries in psutil.net_if_addrs().items():
            for a in entries:
                if a.family==socket.AF_INET and not a.address.startswith("127."):ips.append(f"{name}: {a.address}")
        disks=[]
        for d in psutil.disk_partitions(all=False):
            try:
                u=psutil.disk_usage(d.mountpoint);disks.append(f"{d.device}  {size_text(u.used)} / {size_text(u.total)} used ({u.percent}%)")
            except Exception:pass
        s=(f"HOSTNAME       : {socket.gethostname()}\nOS             : {platform.platform()}\nCPU            : {platform.processor() or 'Not reported'}\n"
           f"CPU CORES      : {psutil.cpu_count(logical=False)} physical / {psutil.cpu_count()} logical\nCPU LOAD       : {cpu:.1f}%\n"
           f"RAM            : {size_text(ram.used)} / {size_text(ram.total)} ({ram.percent:.1f}%)\n"
           f"BOOT TIME      : {datetime.fromtimestamp(psutil.boot_time())}\n\nNETWORK ADDRESSES\n"+"\n".join(ips)+
           "\n\nVOLUMES\n"+"\n".join(disks))
        self.set_text(self.over,s)

    def update_net(self):
        rows=[];stats=psutil.net_if_stats();addrs=psutil.net_if_addrs()
        for name,st in stats.items():
            ip=[a.address for a in addrs.get(name,[]) if a.family==socket.AF_INET]
            rows.append(f"{name}\n  UP={st.isup} SPEED={st.speed} Mbps MTU={st.mtu} IPv4={', '.join(ip) or '—'}")
        self.set_text(self.nettext,f"DOWNLOAD {rate(self.down)}    UPLOAD {rate(self.up)}\n\n"+"\n\n".join(rows))

    def refresh_wifi(self):
        def work():
            d=wifi_info(); self.after(0,lambda:self.set_text(self.wifitext,"\n".join(f"{k:24}: {v}" for k,v in d.items())))
        threading.Thread(target=work,daemon=True).start()

    def refresh_smart(self):
        self.smartnote.config(text="Querying Windows Storage Reliability counters...")
        def work():
            data=get_smart();self.after(0,self.show_smart,data)
        threading.Thread(target=work,daemon=True).start()

    def show_smart(self,data):
        self.smart.delete(*self.smart.get_children())
        if not data:self.smartnote.config(text="No Storage Reliability data returned. Try Administrator mode or vendor diagnostics; the driver/controller may not expose SMART.");return
        for d in data:
            def v(k):return "—" if d.get(k) is None or d.get(k)=="" else str(d.get(k))
            self.smart.insert("","end",values=(v("Name"),v("Media"),v("Health"),v("Temperature"),v("Wear"),v("PowerOnHours"),v("ReadErrors"),v("WriteErrors"),v("SizeGB"),v("Status")))
        self.smartnote.config(text="Only driver/firmware-exposed values are shown. Use manufacturer diagnostics for full NVMe SMART logs.")

    def refresh_sensors(self):
        def work():
            data=sensor_data();self.after(0,self.show_sensors,data)
        threading.Thread(target=work,daemon=True).start()

    def show_sensors(self,data):
        lines=[f"HOST: {socket.gethostname()}",f"OS: {platform.platform()}",""]
        if not data:
            lines += ["LibreHardwareMonitor WMI sensor provider not detected.",
                      "Optional setup: install LibreHardwareMonitor, run it as Administrator and enable its WMI interface.",
                      "Then click REFRESH SENSOR DATA.","",
                      "Standard telemetry: CPU/RAM utilization, volume usage, network adapters."]
        else:
            for s in data:lines.append(f"{s.get('SensorType','Sensor'):14} {s.get('Name','Unknown'):34} {s.get('Value','—')}  [{s.get('Identifier','')}]")
        self.set_text(self.hw,"\n".join(lines))

    def start_ping(self):
        if self.ping_running:return
        host=self.host.get().strip()
        if not host:return
        self.ping_running=True;self.ping_stop=False;self.pingbtn.config(state="disabled")
        threading.Thread(target=self.ping_worker,args=(host,),daemon=True).start()

    def ping_worker(self,host):
        self.after(0,lambda:self.pingstatus.set(f"Pinging {host} every second..."))
        while not self.ping_stop and self.running:
            start=time.perf_counter()
            try:
                p=subprocess.run(["ping","-n","1","-w","1500",host],capture_output=True,text=True,timeout=3,
                    creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
                m=re.search(r"time[=<]\s*([\d.]+)\s*ms",p.stdout,re.I); ms=float(m.group(1)) if m else None
                result=f"{datetime.now():%H:%M:%S}  {host:<24}  {ms:.1f} ms" if ms is not None else f"{datetime.now():%H:%M:%S}  {host:<24}  TIMEOUT / NO REPLY"
            except Exception:result=f"{datetime.now():%H:%M:%S}  {host}  ERROR"
            self.after(0,lambda r=result:self.append_ping(r));time.sleep(max(0,1-(time.perf_counter()-start)))
        self.ping_running=False;self.after(0,lambda:self.pingbtn.config(state="normal"))
        self.after(0,lambda:self.pingstatus.set("Ping monitor stopped."))

    def append_ping(self,line):
        self.pinglog.insert("end",line+"\n");self.pinglog.see("end")

    def stop_ping(self):self.ping_stop=True

    def scan_lan(self):
        if self.scan_running:return
        local=None
        for entries in psutil.net_if_addrs().values():
            for a in entries:
                if a.family==socket.AF_INET and not a.address.startswith(("127.","169.254.")):
                    try:
                        net=ipaddress.ip_interface(f"{a.address}/{a.netmask}").network
                        if net.prefixlen>=24:local=net;break
                    except Exception:pass
            if local:break
        if not local:messagebox.showwarning("LAN scan","Could not determine a local IPv4 /24 network.");return
        self.scan_running=True;self.pingstatus.set(f"Scanning {local} (ICMP sweep)...")
        self.append_ping(f"--- LAN scan {local} started {datetime.now()} ---")
        def work():
            found=[]
            for ip in local.hosts():
                if not self.running:break
                try:
                    p=subprocess.run(["ping","-n","1","-w","350",str(ip)],capture_output=True,text=True,timeout=1.5,
                        creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
                    if p.returncode==0:found.append(str(ip))
                except Exception:pass
            self.after(0,self.lan_done,local,found)
        threading.Thread(target=work,daemon=True).start()

    def lan_done(self,net,found):
        self.scan_running=False
        self.append_ping(f"--- LAN scan complete: {len(found)} responding host(s) ---")
        for ip in found:self.append_ping(f"RESPONDING DEVICE: {ip}")
        self.pingstatus.set(f"LAN scan complete: {len(found)} responding hosts on {net}. Firewall rules may hide devices.")

    def close(self):
        self.running=False;self.ping_stop=True;self.destroy()

if __name__=="__main__":
    if os.name!="nt":
        print("Windows 10/11 required.");sys.exit(1)
    psutil.cpu_percent(interval=None)
    CyberMonitor().mainloop()
