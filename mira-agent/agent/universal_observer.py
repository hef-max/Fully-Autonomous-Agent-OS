"""
Universal System Observer - God Mode System Monitor
Collects EVERYTHING about system state
"""
import psutil
import platform
import time
from typing import Dict, Any, List
from datetime import datetime
import json


class UniversalObserver:
    """God-mode system observer with full OS access"""
    
    def __init__(self):
        self.context = {}
        self.history = []  # Last 10 contexts for trend analysis
        self.max_history = 10
        
        # Platform specific
        self.is_windows = platform.system() == "Windows"
        self.is_linux = platform.system() == "Linux"
        self.is_mac = platform.system() == "Darwin"
        
        # Initialize platform-specific modules
        if self.is_windows:
            try:
                import wmi
                self.wmi = wmi.WMI()
            except ImportError:
                self.wmi = None
                print("⚠️ WMI not available (install: pip install wmi)")
        
        print("✅ Universal Observer initialized")
    
    def collect_context(self) -> Dict[str, Any]:
        """Collect EVERYTHING about system state"""
        
        self.context = {
            "timestamp": datetime.now().isoformat(),
            
            # Hardware
            "cpu": self._get_cpu_info(),
            "memory": self._get_memory_info(),
            "disk": self._get_disk_info(),
            "battery": self._get_battery_info(),
            "gpu": self._get_gpu_info(),
            
            # System
            "os": self._get_os_info(),
            "uptime": self._get_uptime(),
            "network": self._get_network_info(),
            "boot_time": datetime.fromtimestamp(psutil.boot_time()).isoformat(),
            
            # Processes
            "process_count": len(psutil.pids()),
            "top_cpu": self._get_top_cpu_processes(5),
            "top_memory": self._get_top_memory_processes(5),
            
            # Active Window
            "active_window": self._get_active_window(),
            "open_apps": self._get_open_applications(),
            
            # User Activity
            "idle_time": self._get_idle_time(),
            
            # Environment
            "temperature": self._get_temperature(),
            "fans": self._get_fan_speeds(),
        }
        
        # Add to history for trend analysis
        self.history.append(self.context)
        if len(self.history) > self.max_history:
            self.history.pop(0)
        
        return self.context
    
    def _get_cpu_info(self) -> Dict:
        """CPU state"""
        cpu_percent = psutil.cpu_percent(interval=0.5, percpu=False)
        cpu_freq = psutil.cpu_freq()
        
        return {
            "usage_percent": cpu_percent,
            "per_core": psutil.cpu_percent(interval=0, percpu=True),
            "frequency_current": cpu_freq.current if cpu_freq else 0,
            "frequency_max": cpu_freq.max if cpu_freq else 0,
            "cores_physical": psutil.cpu_count(logical=False),
            "cores_logical": psutil.cpu_count(logical=True),
            "temperature": self._get_cpu_temperature(),
            "status": self._classify_cpu_usage(cpu_percent),
        }
    
    def _classify_cpu_usage(self, usage: float) -> str:
        """Classify CPU usage level"""
        if usage < 30:
            return "idle"
        elif usage < 60:
            return "normal"
        elif usage < 80:
            return "high"
        else:
            return "critical"
    
    def _get_cpu_temperature(self) -> float:
        """Get CPU temperature"""
        try:
            if self.is_windows and self.wmi:
                # Windows WMI temperature
                temps = self.wmi.Win32_TemperatureProbe()
                if temps:
                    return temps[0].CurrentReading / 10.0
            else:
                # Linux/Mac psutil
                temps = psutil.sensors_temperatures()
                if temps:
                    for name, entries in temps.items():
                        if 'coretemp' in name.lower() or 'cpu' in name.lower():
                            if entries:
                                return entries[0].current
        except:
            pass
        return None
    
    def _get_memory_info(self) -> Dict:
        """RAM state"""
        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()
        
        return {
            "total_gb": round(mem.total / (1024**3), 2),
            "available_gb": round(mem.available / (1024**3), 2),
            "used_gb": round(mem.used / (1024**3), 2),
            "percent": mem.percent,
            "swap_total_gb": round(swap.total / (1024**3), 2),
            "swap_used_gb": round(swap.used / (1024**3), 2),
            "swap_percent": swap.percent,
            "status": self._classify_memory_usage(mem.percent),
        }
    
    def _classify_memory_usage(self, usage: float) -> str:
        """Classify memory usage level"""
        if usage < 50:
            return "idle"
        elif usage < 75:
            return "normal"
        elif usage < 90:
            return "high"
        else:
            return "critical"
    
    def _get_disk_info(self) -> Dict:
        """Disk state"""
        disks = {}
        for partition in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                disks[partition.device] = {
                    "mountpoint": partition.mountpoint,
                    "fstype": partition.fstype,
                    "total_gb": round(usage.total / (1024**3), 2),
                    "used_gb": round(usage.used / (1024**3), 2),
                    "free_gb": round(usage.free / (1024**3), 2),
                    "percent": usage.percent,
                    "status": "low" if usage.percent > 90 else "normal",
                }
            except:
                pass
        
        # Disk I/O
        try:
            io = psutil.disk_io_counters()
            disks["io"] = {
                "read_mb": round(io.read_bytes / (1024**2), 2),
                "write_mb": round(io.write_bytes / (1024**2), 2),
            }
        except:
            pass
        
        return disks
    
    def _get_battery_info(self) -> Dict:
        """Battery state"""
        try:
            battery = psutil.sensors_battery()
            if battery:
                time_left = None
                if battery.secsleft != -1 and battery.secsleft != -2:
                    time_left = round(battery.secsleft / 60, 1)  # minutes
                
                return {
                    "percent": battery.percent,
                    "plugged": battery.power_plugged,
                    "time_left_minutes": time_left,
                    "status": self._classify_battery(battery.percent, battery.power_plugged),
                }
        except:
            pass
        return None
    
    def _classify_battery(self, percent: float, plugged: bool) -> str:
        """Classify battery state"""
        if plugged:
            return "charging"
        elif percent < 15:
            return "critical"
        elif percent < 30:
            return "low"
        else:
            return "normal"
    
    def _get_gpu_info(self) -> List[Dict]:
        """GPU state"""
        gpus = []
        try:
            import GPUtil
            for gpu in GPUtil.getGPUs():
                gpus.append({
                    "id": gpu.id,
                    "name": gpu.name,
                    "load_percent": round(gpu.load * 100, 1),
                    "memory_used_mb": gpu.memoryUsed,
                    "memory_total_mb": gpu.memoryTotal,
                    "memory_percent": round((gpu.memoryUsed / gpu.memoryTotal) * 100, 1),
                    "temperature": gpu.temperature,
                })
        except ImportError:
            pass
        except Exception as e:
            print(f"GPU info error: {e}")
        
        return gpus
    
    def _get_os_info(self) -> Dict:
        """OS information"""
        return {
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "python_version": platform.python_version(),
        }
    
    def _get_uptime(self) -> Dict:
        """System uptime"""
        boot_time = psutil.boot_time()
        uptime_seconds = time.time() - boot_time
        
        hours = int(uptime_seconds // 3600)
        minutes = int((uptime_seconds % 3600) // 60)
        
        return {
            "seconds": int(uptime_seconds),
            "hours": hours,
            "minutes": minutes,
            "human": f"{hours}h {minutes}m",
        }
    
    def _get_network_info(self) -> Dict:
        """Network state"""
        net_io = psutil.net_io_counters()
        
        return {
            "bytes_sent_mb": round(net_io.bytes_sent / (1024**2), 2),
            "bytes_recv_mb": round(net_io.bytes_recv / (1024**2), 2),
            "packets_sent": net_io.packets_sent,
            "packets_recv": net_io.packets_recv,
            "errors_in": net_io.errin,
            "errors_out": net_io.errout,
        }
    
    def _get_top_cpu_processes(self, n: int = 5) -> List[Dict]:
        """Top CPU-consuming processes"""
        procs = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent']):
            try:
                info = proc.info
                if info['cpu_percent'] > 0:
                    procs.append({
                        "pid": info['pid'],
                        "name": info['name'],
                        "cpu_percent": round(info['cpu_percent'], 1),
                    })
            except:
                pass
        
        return sorted(procs, key=lambda x: x['cpu_percent'], reverse=True)[:n]
    
    def _get_top_memory_processes(self, n: int = 5) -> List[Dict]:
        """Top memory-consuming processes"""
        procs = []
        for proc in psutil.process_iter(['pid', 'name', 'memory_percent']):
            try:
                info = proc.info
                if info['memory_percent'] > 0:
                    procs.append({
                        "pid": info['pid'],
                        "name": info['name'],
                        "memory_percent": round(info['memory_percent'], 1),
                    })
            except:
                pass
        
        return sorted(procs, key=lambda x: x['memory_percent'], reverse=True)[:n]
    
    def _get_active_window(self) -> Dict:
        """Currently active window"""
        try:
            if self.is_windows:
                import win32gui
                hwnd = win32gui.GetForegroundWindow()
                title = win32gui.GetWindowText(hwnd)
                return {
                    "title": title,
                    "hwnd": hwnd,
                }
            # TODO: Linux/Mac implementation
        except:
            pass
        return {"title": "Unknown", "hwnd": None}
    
    def _get_open_applications(self) -> List[str]:
        """All open application names"""
        apps = set()
        for proc in psutil.process_iter(['name']):
            try:
                apps.add(proc.info['name'])
            except:
                pass
        return sorted(list(apps))[:20]  # Top 20
    
    def _get_idle_time(self) -> float:
        """User idle time in seconds"""
        try:
            if self.is_windows:
                import ctypes
                class LASTINPUTINFO(ctypes.Structure):
                    _fields_ = [('cbSize', ctypes.c_uint), ('dwTime', ctypes.c_uint)]
                
                lii = LASTINPUTINFO()
                lii.cbSize = ctypes.sizeof(LASTINPUTINFO)
                ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii))
                millis = ctypes.windll.kernel32.GetTickCount() - lii.dwTime
                return millis / 1000.0
        except:
            pass
        return 0
    
    def _get_temperature(self) -> Dict:
        """System temperatures"""
        temps = {}
        try:
            if not self.is_windows:
                sensors = psutil.sensors_temperatures()
                for name, entries in sensors.items():
                    temps[name] = [
                        {"label": e.label, "current": e.current, "high": e.high}
                        for e in entries
                    ]
        except:
            pass
        return temps
    
    def _get_fan_speeds(self) -> Dict:
        """Fan speeds"""
        fans = {}
        try:
            if not self.is_windows:
                sensors = psutil.sensors_fans()
                for name, entries in sensors.items():
                    fans[name] = [
                        {"label": e.label, "current": e.current}
                        for e in entries
                    ]
        except:
            pass
        return fans
    
    def get_context_summary(self) -> str:
        """Human-readable context summary for LLM"""
        ctx = self.context
        
        lines = []
        lines.append("=== SYSTEM CONTEXT ===")
        
        # CPU
        cpu = ctx.get('cpu', {})
        lines.append(f"CPU: {cpu.get('usage_percent', 0):.1f}% [{cpu.get('status', 'unknown')}]")
        if cpu.get('temperature'):
            lines.append(f"  Temperature: {cpu.get('temperature'):.1f}°C")
        
        # Memory
        mem = ctx.get('memory', {})
        lines.append(f"RAM: {mem.get('used_gb', 0):.1f}/{mem.get('total_gb', 0):.1f}GB ({mem.get('percent', 0):.1f}%) [{mem.get('status', 'unknown')}]")
        if mem.get('swap_percent', 0) > 10:
            lines.append(f"  Swap: {mem.get('swap_percent', 0):.1f}% (system swapping!)")
        
        # Battery
        battery = ctx.get('battery')
        if battery:
            lines.append(f"Battery: {battery['percent']:.0f}% [{battery['status']}]")
            if battery.get('time_left_minutes'):
                lines.append(f"  Time left: {battery['time_left_minutes']:.0f} minutes")
        
        # Disk
        disks = ctx.get('disk', {})
        for device, info in disks.items():
            if device != 'io' and info.get('percent', 0) > 80:
                lines.append(f"Disk {device}: {info['percent']:.0f}% full (LOW SPACE!)")
        
        # Active window
        active = ctx.get('active_window', {})
        if active.get('title'):
            lines.append(f"Active: {active['title']}")
        
        # Top processes
        top_cpu = ctx.get('top_cpu', [])
        if top_cpu and top_cpu[0].get('cpu_percent', 0) > 20:
            lines.append(f"High CPU: {top_cpu[0]['name']} ({top_cpu[0]['cpu_percent']:.0f}%)")
        
        top_mem = ctx.get('top_memory', [])
        if top_mem and top_mem[0].get('memory_percent', 0) > 10:
            lines.append(f"High RAM: {top_mem[0]['name']} ({top_mem[0]['memory_percent']:.0f}%)")
        
        # Idle time
        idle = ctx.get('idle_time', 0)
        if idle > 300:  # 5 minutes
            lines.append(f"User idle: {int(idle/60)} minutes")
        
        # Uptime
        uptime = ctx.get('uptime', {})
        lines.append(f"Uptime: {uptime.get('human', 'unknown')}")
        
        return "\n".join(lines)
    
    def get_json_context(self) -> str:
        """JSON context for LLM"""
        return json.dumps(self.context, indent=2, default=str)
    
    def analyze_trends(self) -> Dict:
        """Analyze trends from history"""
        if len(self.history) < 2:
            return {}
        
        trends = {}
        
        # CPU trend
        cpu_usage = [h['cpu']['usage_percent'] for h in self.history]
        trends['cpu_trending'] = 'up' if cpu_usage[-1] > cpu_usage[0] else 'down'
        trends['cpu_avg'] = sum(cpu_usage) / len(cpu_usage)
        
        # Memory trend
        mem_usage = [h['memory']['percent'] for h in self.history]
        trends['memory_trending'] = 'up' if mem_usage[-1] > mem_usage[0] else 'down'
        trends['memory_avg'] = sum(mem_usage) / len(mem_usage)
        
        return trends
