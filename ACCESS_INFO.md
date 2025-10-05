# 🌐 MyFinanceHub - Quick Access Guide (WSL)

## 🪟 You're Running on WSL!

- **Windows IP**: 192.168.2.199
- **WSL IP**: 172.22.127.222

---

## ✅ QUICK START - Access from Windows Browser

**Use localhost (Works immediately!):**

### Main Application (Frontend)
```
http://localhost:8501
```

### API Backend
```
http://localhost:8000
```

### API Documentation (Interactive)
```
http://localhost:8000/docs
```

---

## 📱 Access from Other Devices (Requires Setup)

To access from other devices, you need to set up port forwarding first.

### Step 1: Run Port Forwarding Script

In **Windows PowerShell (as Administrator)**:

```powershell
cd C:\path\to\myfinancehub
.\setup_wsl_access.ps1
```

Or manually:
```powershell
netsh interface portproxy add v4tov4 listenport=8501 listenaddress=0.0.0.0 connectport=8501 connectaddress=172.22.127.222
netsh interface portproxy add v4tov4 listenport=8000 listenaddress=0.0.0.0 connectport=8000 connectaddress=172.22.127.222
```

### Step 2: Share These URLs

After port forwarding is set up:

```
http://192.168.2.199:8501
```

---

## 💻 Access from Server Machine (Local)

### Main Application
```
http://localhost:8501
```

### API Backend
```
http://localhost:8000
```

### API Documentation
```
http://localhost:8000/docs
```

---

## 🚀 How to Start

```bash
# Start both backend and frontend
./start_all.sh

# Or start separately:
./start_backend.sh  # Terminal 1
./start_frontend.sh # Terminal 2

# Show access info anytime
./show_access_info.sh
```

---

## 📱 Device-Specific Instructions

### From Desktop/Laptop (Same Network)
1. Open any browser (Chrome, Firefox, Safari, Edge)
2. Navigate to: `http://192.168.2.199:8501`
3. Start using MyFinanceHub!

### From Mobile Phone/Tablet
1. Connect to the same WiFi network
2. Open mobile browser
3. Go to: `http://192.168.2.199:8501`
4. Bookmark it for easy access

### From Another Computer on Network
1. Ensure it's on the same network (192.168.2.x)
2. Open browser
3. Navigate to: `http://192.168.2.199:8501`

---

## 🔥 Firewall Setup (If Needed)

If other devices can't connect, open the required ports:

```bash
# Ubuntu/Debian
sudo ufw allow 8000/tcp
sudo ufw allow 8501/tcp
sudo ufw status

# Check if ports are open
sudo netstat -tulpn | grep -E '8000|8501'
```

---

## ✅ Verification Steps

1. **Check services are running:**
   ```bash
   ./show_access_info.sh
   ```

2. **Test from server:**
   - Open: http://localhost:8501
   - Should see MyFinanceHub interface

3. **Test from another device:**
   - Open: http://192.168.2.199:8501
   - Should see the same interface

4. **Test API:**
   ```bash
   curl http://192.168.2.199:8000/health
   ```
   Should return: `{"status":"healthy","service":"MyFinanceHub API"}`

---

## 🎯 Quick Reference Card

```
┌─────────────────────────────────────────────────┐
│  MyFinanceHub - Access Information              │
├─────────────────────────────────────────────────┤
│  Server IP: 192.168.2.199                       │
│                                                  │
│  🌐 Main App:                                   │
│     http://192.168.2.199:8501                   │
│                                                  │
│  📚 API Docs:                                   │
│     http://192.168.2.199:8000/docs              │
│                                                  │
│  Requirements:                                   │
│  • Same network (192.168.2.x)                   │
│  • Ports 8000 & 8501 open                       │
└─────────────────────────────────────────────────┘
```

---

## 🔒 Security Notes

### Current Setup (Local Network Only)
✅ Safe for home/office use
- Only accessible from same network
- No internet exposure
- No authentication required

### If You Need Internet Access
⚠️ **Not recommended without security measures**

Consider:
1. Set up VPN for remote access
2. Add authentication/login system
3. Enable HTTPS with SSL certificate
4. Use reverse proxy (Nginx)

---

## 🛠️ Troubleshooting

### Problem: Can't access from other device

**Solution 1: Check firewall**
```bash
sudo ufw allow 8000/tcp
sudo ufw allow 8501/tcp
```

**Solution 2: Verify services are running**
```bash
ps aux | grep -E 'uvicorn|streamlit'
```

**Solution 3: Check network connectivity**
```bash
ping 192.168.2.199
```

**Solution 4: Verify ports are listening**
```bash
sudo netstat -tulpn | grep -E '8000|8501'
```
Should show `0.0.0.0:8000` and `0.0.0.0:8501`

---

## 📞 Quick Commands

```bash
# Show access info
./show_access_info.sh

# Start application
./start_all.sh

# Stop application
# Press Ctrl+C in the terminal

# Check if running
curl http://localhost:8000/health

# View logs
tail -f logs/backend.log
```

---

## 🎉 You're All Set!

**Share this URL with your team/family:**
```
http://192.168.2.199:8501
```

**Bookmark it on your devices for quick access!**

---

**Developed by:** Lalit Nayyar (lalitnayyar@gmail.com)
