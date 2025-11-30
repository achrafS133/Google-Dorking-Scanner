# Google Dorking Scanner - Usage Examples

## 🎯 Practical Examples

### Example 1: Basic GUI Mode (Easiest)
```powershell
# Just launch the GUI
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"
python main.py
```
**What happens:**
- Opens a beautiful dark-mode GUI window
- Enter target domain in the text field (e.g., "example.com")
- Click "Start" button
- Watch results appear in real-time

---

### Example 2: Quick CLI Scan
```powershell
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"
python main.py --target tesla.com
```
**What happens:**
- Scans tesla.com for vulnerabilities
- Shows progress in terminal
- Saves results to: `output/tesla.com/result/`

---

### Example 3: Using Auto-Fetched Proxies (Avoid Google Blocking)
```powershell
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"
python main.py
```
**In the GUI:**
1. Click "Auto Proxies" button
2. Wait for proxies to download (shows count in logs)
3. Enter target domain
4. Click "Start"

**Result:** Uses rotating proxies to avoid Google rate limiting!

---

### Example 4: Create Your Own Proxy List
```powershell
# First, create a proxy file
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"
echo 123.45.67.89:8080 > my_proxies.txt
echo 98.76.54.32:3128 >> my_proxies.txt

# Then use it
python main.py --target github.com --proxy-file my_proxies.txt
```
**What happens:**
- Uses your custom proxies
- Rotates through them automatically

---

### Example 5: Deep Scan (Validates Vulnerabilities)
```powershell
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"
python main.py
```
**In the GUI:**
1. Enter target: `example.com`
2. ✅ Check "Deep Scan" checkbox
3. Click "Start"

**What it does:**
- Finds potential vulnerabilities
- **ACTUALLY VISITS** each URL
- Checks for exposed API keys, passwords, database credentials
- Marks CRITICAL findings in RED

---

### Example 6: Using Google Custom Search API (Never Get Blocked!)
```powershell
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"
python main.py
```
**In the GUI:**
1. Click "Setup API" button
2. Enter your Google API Key
3. Enter your Custom Search Engine ID (CX)
4. ✅ Check "Use API" checkbox
5. Enter target and click "Start"

**Benefits:**
- 100 free searches per day
- NEVER blocked by Google
- Faster results
- More reliable

**How to get API credentials:**
1. Go to: https://console.cloud.google.com/
2. Create project → Enable "Custom Search API"
3. Get API key from credentials
4. Create search engine at: https://cse.google.com/
5. Get CX ID

---

### Example 7: Resume Interrupted Scan
```powershell
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"

# Start a scan
python main.py --target microsoft.com

# Press Ctrl+C to stop it

# Resume later
python main.py --target microsoft.com --resume
```
**What happens:**
- Continues from where you stopped
- Doesn't repeat completed dorks
- Saves progress automatically

---

### Example 8: Single Proxy Mode
```powershell
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"
python main.py --target facebook.com --proxy http://127.0.0.1:8080
```
**Use case:** When you have Burp Suite or another proxy running locally

---

### Example 9: Real Production Scan Workflow
```powershell
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"

# 1. Launch GUI
python main.py

# In GUI:
# 2. Click "Auto Proxies" (get ~200+ proxies)
# 3. Check "Deep Scan" 
# 4. Check "Use API" (if configured)
# 5. Enter target: yourcompany.com
# 6. Click "Start"
# 7. Watch the magic happen!

# Results saved to: output/yourcompany.com/result/
```

---

### Example 10: Batch Scan Multiple Targets
```powershell
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"

# Create a simple batch script
@"
python main.py --target target1.com
python main.py --target target2.com
python main.py --target target3.com
"@ | Out-File -FilePath batch_scan.bat

# Run it
.\batch_scan.bat
```

---

## 📊 What Gets Scanned?

The scanner looks for **28 different vulnerability types**:

1. **Exposed Environment Files** (.env with passwords)
2. **Admin Panels** (login pages, wp-admin)
3. **Sensitive Logs** (error logs, debug info)
4. **Public Credentials** (password files, API keys)
5. **Database Dumps** (.sql files, backups)
6. **Directory Listings** (exposed folders)
7. **Misconfigured Servers** (phpinfo, .git folders)
8. **Sensitive Files** (.pem, .key, config files)

---

## 📁 Where Are Results Saved?

```
output/
└── [target-domain]/
    ├── result/
    │   ├── exposed_env.txt
    │   ├── admin_panels.txt
    │   ├── sensitive_logs.txt
    │   └── ... (one file per category)
    ├── log.txt (info logs)
    ├── error_log.txt (errors)
    └── queue.json (for resume feature)
```

---

## 🎨 GUI Features

### Status Colors:
- 🟢 **Green "Checked"** = URL validated, safe
- 🔴 **Red "CRITICAL"** = Real vulnerability found!
- ⚪ **White "Found"** = Found by Google, not validated

### Buttons:
- **Setup API** = Configure Google Custom Search API
- **Auto Proxies** = Download fresh proxies automatically
- **Load Proxies** = Use your own proxy list file
- **Start** = Begin new scan
- **Resume** = Continue previous scan
- **Stop** = Pause/stop current scan

---

## 💡 Pro Tips

1. **Use API mode** for reliable scans (100 free/day)
2. **Enable Deep Scan** to validate findings
3. **Auto Proxies** if you don't have API
4. **Resume feature** for long scans
5. **Double-click** any result to open in browser

---

## ⚠️ Legal Warning

**ONLY scan domains you own or have permission to test!**

This tool is for:
- ✅ Security auditing your own websites
- ✅ Penetration testing with authorization
- ✅ Bug bounty programs

NOT for:
- ❌ Unauthorized scanning
- ❌ Illegal hacking
- ❌ Violating terms of service
