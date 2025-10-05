# Network Access Guide - MyFinanceHub

## 🌐 Accessing from Other Machines

Your MyFinanceHub application is configured to accept connections from other machines on your network.

---

## 📍 Find Your Server IP Address

Run this command on the server machine:

```bash
# Get your local IP address
hostname -I | awk '{print $1}'
```

Or:

```bash
# Alternative method
ip addr show | grep "inet " | grep -v 127.0.0.1 | awk '{print $2}' | cut -d/ -f1
```

**Example output:** `192.168.1.100`

---

## 🚀 Access URLs

Once you have your server IP address, you can access the application from any device on the same network:

### From the Server Machine (localhost)
- **Frontend**: http://localhost:8501
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

### From Other Machines on Network
Replace `192.168.1.100` with your actual server IP:

- **Frontend**: http://192.168.1.100:8501
- **Backend API**: http://192.168.1.100:8000
- **API Documentation**: http://192.168.1.100:8000/docs

---

## 🔥 Firewall Configuration

### Ubuntu/Debian (UFW)

```bash
# Allow port 8000 (Backend API)
sudo ufw allow 8000/tcp

# Allow port 8501 (Frontend)
sudo ufw allow 8501/tcp

# Check firewall status
sudo ufw status
```

### CentOS/RHEL (firewalld)

```bash
# Allow port 8000
sudo firewall-cmd --permanent --add-port=8000/tcp

# Allow port 8501
sudo firewall-cmd --permanent --add-port=8501/tcp

# Reload firewall
sudo firewall-cmd --reload
```

### Check if ports are open

```bash
# Check if ports are listening
sudo netstat -tulpn | grep -E '8000|8501'

# Or using ss
sudo ss -tulpn | grep -E '8000|8501'
```

---

## 📱 Access from Different Devices

### Desktop/Laptop (Same Network)
1. Open any web browser (Chrome, Firefox, Safari, Edge)
2. Navigate to: `http://YOUR_SERVER_IP:8501`
3. Example: `http://192.168.1.100:8501`

### Mobile Phone/Tablet (Same Network)
1. Connect to the same WiFi network
2. Open mobile browser
3. Navigate to: `http://YOUR_SERVER_IP:8501`
4. Example: `http://192.168.1.100:8501`

### From Internet (Advanced)

⚠️ **Security Warning**: Exposing to the internet requires proper security measures!

**Option 1: Port Forwarding (Not Recommended for Production)**
1. Configure router port forwarding: External Port → Internal IP:8501
2. Access via: `http://YOUR_PUBLIC_IP:8501`
3. **Security Risk**: No authentication, no HTTPS

**Option 2: VPN (Recommended)**
1. Set up VPN server (OpenVPN, WireGuard)
2. Connect to VPN from remote location
3. Access via local IP: `http://192.168.1.100:8501`

**Option 3: Reverse Proxy with HTTPS (Best for Production)**
1. Set up Nginx/Apache with SSL certificate
2. Configure reverse proxy to forward to localhost:8501
3. Access via: `https://yourdomain.com`

---

## 🔒 Security Recommendations

### For Local Network Access (Current Setup)
✅ **Safe for home/office networks**
- No authentication required
- Data transmitted in plain text (HTTP)
- Only accessible from same network

### For Internet Access (If Needed)
⚠️ **Implement these security measures:**

1. **Add Authentication**
   - Implement user login system
   - Use JWT tokens or session management
   - Add password protection

2. **Enable HTTPS**
   - Get SSL certificate (Let's Encrypt)
   - Configure reverse proxy (Nginx)
   - Force HTTPS redirect

3. **Use Firewall Rules**
   - Restrict access by IP whitelist
   - Use VPN for remote access
   - Enable fail2ban for brute force protection

4. **Database Security**
   - Use strong passwords
   - Enable database encryption
   - Regular backups

---

## 🛠️ Quick Setup Script

Create a file `show_access_info.sh`:

```bash
#!/bin/bash

echo "======================================"
echo "🌐 MyFinanceHub Network Access Info"
echo "======================================"
echo ""

# Get IP address
IP=$(hostname -I | awk '{print $1}')

echo "📍 Server IP Address: $IP"
echo ""
echo "🔗 Access URLs:"
echo "   Local:    http://localhost:8501"
echo "   Network:  http://$IP:8501"
echo ""
echo "📚 API Documentation:"
echo "   Local:    http://localhost:8000/docs"
echo "   Network:  http://$IP:8000/docs"
echo ""
echo "======================================"
echo ""
echo "📱 Share this with other devices:"
echo "   http://$IP:8501"
echo ""
echo "⚠️  Make sure firewall allows ports 8000 and 8501"
echo "======================================"
```

Make it executable:
```bash
chmod +x show_access_info.sh
./show_access_info.sh
```

---

## 🧪 Testing Network Access

### From Another Machine

1. **Test Backend API:**
   ```bash
   curl http://YOUR_SERVER_IP:8000/health
   ```
   Expected: `{"status":"healthy","service":"MyFinanceHub API"}`

2. **Test Frontend:**
   Open browser and navigate to: `http://YOUR_SERVER_IP:8501`

### Troubleshooting

**Problem: Cannot connect from other machine**

1. **Check if services are running:**
   ```bash
   ps aux | grep -E 'uvicorn|streamlit'
   ```

2. **Check if ports are listening on 0.0.0.0:**
   ```bash
   sudo netstat -tulpn | grep -E '8000|8501'
   ```
   Should show: `0.0.0.0:8000` and `0.0.0.0:8501`

3. **Check firewall:**
   ```bash
   sudo ufw status
   ```

4. **Ping the server:**
   ```bash
   ping YOUR_SERVER_IP
   ```

5. **Test port connectivity:**
   ```bash
   telnet YOUR_SERVER_IP 8501
   # Or
   nc -zv YOUR_SERVER_IP 8501
   ```

---

## 📋 Quick Reference Card

```
┌─────────────────────────────────────────────────┐
│  MyFinanceHub - Network Access                  │
├─────────────────────────────────────────────────┤
│  Server IP: [YOUR_IP_HERE]                      │
│                                                  │
│  Frontend:  http://[YOUR_IP]:8501              │
│  Backend:   http://[YOUR_IP]:8000              │
│  API Docs:  http://[YOUR_IP]:8000/docs         │
│                                                  │
│  Ports Required:                                │
│  - 8000 (Backend API)                          │
│  - 8501 (Frontend UI)                          │
└─────────────────────────────────────────────────┘
```

---

## 🎯 Example Scenarios

### Scenario 1: Home Network
- **Server**: Desktop at 192.168.1.100
- **Access from**: Laptop, phone, tablet on same WiFi
- **URL**: http://192.168.1.100:8501
- **Security**: Local network only, no internet exposure

### Scenario 2: Office Network
- **Server**: Office computer at 10.0.0.50
- **Access from**: Colleagues on same office network
- **URL**: http://10.0.0.50:8501
- **Security**: Behind corporate firewall

### Scenario 3: Remote Access (VPN)
- **Server**: Home server at 192.168.1.100
- **Access from**: Anywhere via VPN
- **URL**: http://192.168.1.100:8501 (through VPN tunnel)
- **Security**: Encrypted VPN connection

---

## ✅ Verification Checklist

- [ ] Server IP address identified
- [ ] Firewall ports 8000 and 8501 opened
- [ ] Services running on 0.0.0.0 (not localhost)
- [ ] Tested access from another device
- [ ] Documented access URLs for users
- [ ] Security measures considered (if internet-facing)

---

## 📞 Support

If you encounter issues:
1. Check firewall settings
2. Verify services are running
3. Ensure devices are on same network
4. Check server logs: `tail -f logs/backend.log`

**Developed by:** Lalit Nayyar (lalitnayyar@gmail.com)
