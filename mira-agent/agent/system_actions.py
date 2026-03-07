"""
System Actions - God Mode Operations
Actions that control the OS at system level
"""
import os
import sys
import psutil
import subprocess
from typing import Dict, List
from config import settings


class SystemActions:
    """System-level actions with god mode access"""
    
    @staticmethod
    def kill_process(name: str = None, pid: int = None) -> Dict:
        """Kill a process by name or PID"""
        try:
            killed = []
            
            if pid:
                # Kill by PID
                proc = psutil.Process(pid)
                proc_name = proc.name()
                proc.terminate()
                proc.wait(timeout=3)
                killed.append(proc_name)
                
            elif name:
                # Kill by name (may kill multiple)
                for proc in psutil.process_iter(['pid', 'name']):
                    if proc.info['name'].lower() == name.lower():
                        proc.terminate()
                        killed.append(proc.info['name'])
                
                # Wait for all to terminate
                gone, alive = psutil.wait_procs(psutil.process_iter(), timeout=3)
            
            return {
                "success": True,
                "killed": killed,
                "message": f"Killed {len(killed)} process(es): {', '.join(killed)}"
            }
            
        except psutil.NoSuchProcess:
            return {"success": False, "error": "Process not found"}
        except psutil.AccessDenied:
            return {"success": False, "error": "Access denied (need admin)"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def restart_app(name: str) -> Dict:
        """Restart an application"""
        try:
            # Find and kill process
            killed = False
            for proc in psutil.process_iter(['pid', 'name', 'exe']):
                if proc.info['name'].lower() == name.lower():
                    exe_path = proc.info['exe']
                    proc.terminate()
                    proc.wait(timeout=3)
                    killed = True
                    
                    # Restart
                    if exe_path and os.path.exists(exe_path):
                        subprocess.Popen([exe_path], 
                                       stdout=subprocess.DEVNULL,
                                       stderr=subprocess.DEVNULL)
                        return {
                            "success": True,
                            "message": f"{name} restarted"
                        }
            
            if not killed:
                return {"success": False, "error": f"{name} not running"}
            
            return {"success": True, "message": f"{name} stopped (couldn't restart)"}
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def set_brightness(percent: int) -> Dict:
        """Set screen brightness (0-100)"""
        try:
            if sys.platform == "win32":
                # Windows using WMI
                import wmi
                c = wmi.WMI(namespace='wmi')
                methods = c.WmiMonitorBrightnessMethods()[0]
                methods.WmiSetBrightness(percent, 0)
                
            elif sys.platform == "darwin":
                # macOS
                os.system(f"brightness {percent/100}")
            
            else:
                # Linux
                os.system(f"xbacklight -set {percent}")
            
            return {
                "success": True,
                "message": f"Brightness set to {percent}%"
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def battery_saver_mode(enable: bool = True) -> Dict:
        """Enable/disable battery saver"""
        try:
            if sys.platform == "win32":
                # Windows power plan
                if enable:
                    # Power saver GUID
                    os.system("powercfg /setactive a1841308-3541-4fab-bc81-f71556f20b4a")
                else:
                    # Balanced GUID
                    os.system("powercfg /setactive 381b4222-f694-41f0-9685-ff5bb260df2e")
            
            elif sys.platform == "darwin":
                # macOS
                if enable:
                    os.system("sudo pmset -a lessbright 1")
                else:
                    os.system("sudo pmset -a lessbright 0")
            
            action = "enabled" if enable else "disabled"
            return {
                "success": True,
                "message": f"Battery saver {action}"
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def close_chrome_tabs(keep: int = 3) -> Dict:
        """Close Chrome tabs (keep only N tabs)"""
        try:
            # This requires Chrome extension or automation
            # Simplified: Just restart Chrome
            return SystemActions.restart_app("chrome.exe")
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def disk_cleanup() -> Dict:
        """Run disk cleanup"""
        try:
            if sys.platform == "win32":
                # Windows disk cleanup
                subprocess.Popen(["cleanmgr", "/sagerun:1"],
                               stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL)
                
                return {
                    "success": True,
                    "message": "Disk cleanup started"
                }
            
            return {"success": False, "error": "Not supported on this OS"}
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def lock_screen() -> Dict:
        """Lock the screen"""
        try:
            if sys.platform == "win32":
                import ctypes
                ctypes.windll.user32.LockWorkStation()
            elif sys.platform == "darwin":
                os.system("pmset displaysleepnow")
            else:
                os.system("xdg-screensaver lock")
            
            return {
                "success": True,
                "message": "Screen locked"
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def get_system_info() -> Dict:
        """Get detailed system information"""
        try:
            info = {
                "cpu": {
                    "usage": psutil.cpu_percent(interval=1),
                    "cores": psutil.cpu_count(),
                    "frequency": psutil.cpu_freq()._asdict() if psutil.cpu_freq() else None,
                },
                "memory": {
                    "total_gb": round(psutil.virtual_memory().total / (1024**3), 2),
                    "used_gb": round(psutil.virtual_memory().used / (1024**3), 2),
                    "percent": psutil.virtual_memory().percent,
                },
                "disk": {},
                "battery": None,
            }
            
            # Disk info
            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    info["disk"][partition.device] = {
                        "total_gb": round(usage.total / (1024**3), 2),
                        "used_gb": round(usage.used / (1024**3), 2),
                        "percent": usage.percent,
                    }
                except:
                    pass
            
            # Battery
            battery = psutil.sensors_battery()
            if battery:
                info["battery"] = {
                    "percent": battery.percent,
                    "plugged": battery.power_plugged,
                }
            
            return {
                "success": True,
                "info": info,
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def optimize_performance() -> Dict:
        """Optimize system performance"""
        actions_taken = []
        
        try:
            # Close high CPU processes
            for proc in psutil.process_iter(['name', 'cpu_percent']):
                try:
                    if proc.info['cpu_percent'] > 50:
                        name = proc.info['name']
                        if name.lower() not in ['system', 'svchost.exe', 'explorer.exe']:
                            proc.terminate()
                            actions_taken.append(f"Closed {name}")
                except:
                    pass
            
            # Clear memory cache (Windows)
            if sys.platform == "win32":
                try:
                    os.system("rundll32.exe advapi32.dll,ProcessIdleTasks")
                    actions_taken.append("Cleared memory cache")
                except:
                    pass
            
            return {
                "success": True,
                "actions": actions_taken,
                "message": f"Optimized: {', '.join(actions_taken)}"
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
