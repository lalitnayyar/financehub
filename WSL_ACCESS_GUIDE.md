# 🪟 WSL Access Guide - MyFinanceHub

## You're Running on WSL (Windows Subsystem for Linux)!

Your setup:
- **Windows IP**: 192.168.2.199
- **WSL IP**: 172.22.127.222

---

## ✅ How to Access from Windows Browser

### Option 1: Use localhost (Recommended)
Since you're accessing from the same Windows machine:

```
http://localhost:8501
```

This works because WSL automatically forwards localhost ports to Windows!

### Option 2: Use WSL IP
```
http://172.22.127.222:8501
```

---

## 📱 Access from Other Devices on Network

For other devices to access your WSL application, you need to set up **port forwarding**.

### Quick Fix: Use Windows Port Forwarding

Run this in **Windows PowerShell (as Administrator)**:

```powershell
# Forward port 8501 (Frontend)
netsh interface portproxy add v4tov4 listenport=8501 listenaddress=0.0.0.0 connectport=8501 connectaddress=172.22.127.222

# Forward port 8000 (Backend)
netsh interface portproxy add v4tov4 listenport=8000 listenaddress=0.0.0.0 connectport=8000 connectaddress=172.22.127.222

# Allow through Windows Firewall
New-NetFirewallRule -DisplayName "MyFinanceHub Frontend" -Direction Inbound -LocalPort 8501 -Protocol TCP -Action Allow
New-NetFirewallRule -DisplayName "MyFinanceHub Backend" -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow
```

### After Port Forwarding

**From Windows (same machine):**
```
http://localhost:8501
```

**From other devices on network:**
```
http://192.168.2.199:8501
```

---

## 🔍 Check Current Port Forwarding

In PowerShell (as Administrator):

```powershell
# View current port forwarding rules
netsh interface portproxy show all
```

---

## 🗑️ Remove Port Forwarding (If Needed)

In PowerShell (as Administrator):

```powershell
# Remove port forwarding
netsh interface portproxy delete v4tov4 listenport=8501 listenaddress=0.0.0.0
netsh interface portproxy delete v4tov4 listenport=8000 listenaddress=0.0.0.0
```

---

## 🚀 Quick Start

### 1. Start the Application (in WSL)
```bash
./start_all.sh
```

### 2. Access from Windows Browser
```
http://localhost:8501
```

### 3. (Optional) Set Up Port Forwarding for Network Access
Run the PowerShell commands above to allow access from other devices.

---

## 📋 Access URLs Summary

### From Windows (Same Machine)
✅ **Use this - Works immediately:**
```
Frontend: http://localhost:8501
Backend:  http://localhost:8000
API Docs: http://localhost:8000/docs
```

### From Other Devices (After Port Forwarding)
```
Frontend: http://192.168.2.199:8501
Backend:  http://192.168.2.199:8000
API Docs: http://192.168.2.199:8000/docs
```

### Direct WSL Access (Advanced)
```
Frontend: http://172.22.127.222:8501
Backend:  http://172.22.127.222:8000
```

---

## 🛠️ Troubleshooting

### Problem: localhost:8501 not working

**Check if services are running in WSL:**
```bash
ps aux | grep -E 'uvicorn|streamlit'
```

**Restart services:**
```bash
./start_all.sh
```

### Problem: Other devices can't connect to 192.168.2.199:8501

**Solution: Set up port forwarding (see above)**

**Verify port forwarding is active:**
```powershell
netsh interface portproxy show all
```

**Check Windows Firewall:**
```powershell
Get-NetFirewallRule -DisplayName "MyFinanceHub*"
```

---

## 💡 Alternative: WSL2 with mirrored networking (Windows 11)

If you're on Windows 11, you can enable mirrored networking mode:

1. Create/edit `C:\Users\YourUsername\.wslconfig`:
```ini
[wsl2]
networkingMode=mirrored
```

2. Restart WSL:
```powershell
wsl --shutdown
```

3. Start WSL again and run your app

With mirrored mode, the WSL IP will be the same as Windows IP!

---

## ✅ Recommended Setup

**For personal use (Windows only):**
- Just use `http://localhost:8501` ✅

**For network access (other devices):**
1. Set up port forwarding (PowerShell commands above)
2. Share `http://192.168.2.199:8501` with others
3. Ensure Windows Firewall allows the ports

---

## 📞 Quick Commands

### In WSL (Linux)
```bash
# Start application
./start_all.sh

# Check WSL IP
hostname -I

# Check if services running
ps aux | grep -E 'uvicorn|streamlit'
```

### In PowerShell (Windows - as Administrator)
```powershell
# Set up port forwarding
netsh interface portproxy add v4tov4 listenport=8501 listenaddress=0.0.0.0 connectport=8501 connectaddress=172.22.127.222
netsh interface portproxy add v4tov4 listenport=8000 listenaddress=0.0.0.0 connectport=8000 connectaddress=172.22.127.222

# Check port forwarding
netsh interface portproxy show all

# Add firewall rules
New-NetFirewallRule -DisplayName "MyFinanceHub Frontend" -Direction Inbound -LocalPort 8501 -Protocol TCP -Action Allow
New-NetFirewallRule -DisplayName "MyFinanceHub Backend" -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow
```

---

**Developed by:** Lalit Nayyar (lalitnayyar@gmail.com)
