# REAL WORLD EXAMPLES - Ready to Copy & Run

## 🎯 Example Commands with Real Targets

### ✅ Safe Legal Targets You Can Test RIGHT NOW:

---

## Example 1: Test a Bug Bounty Site (HackerOne)
```powershell
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"
python main.py --target hackerone.com
```
**Why safe:** HackerOne runs a bug bounty program, they welcome security research
**What you'll find:** Possibly exposed admin panels, config files, etc.
**Results saved to:** `output/hackerone.com/result/`

---

## Example 2: GitHub (Has Official Bug Bounty)
```powershell
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"
python main.py --target github.com
```
**Why safe:** GitHub has an official bug bounty program
**What you'll find:** Could find exposed API keys, configs, etc.
**Reward:** Report real bugs to github.com/security

---

## Example 3: Test Vulnerable Site (Designed for Testing)
```powershell
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"
python main.py --target testhtml5.vulnweb.com
```
**Why safe:** Specifically created for security testing
**What you'll find:** Intentional vulnerabilities for practice

---

## Example 4: Quick Demo (Just ran this!)
```powershell
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"
python quick_demo_scan.py
```
**Output:** Tests 3 dorks on testhtml5.vulnweb.com
**Time:** ~20-30 seconds

---

## Example 5: Full Professional Scan with GUI

```powershell
# Step 1: Launch GUI
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"
python main.py
```

**Then in the window:**
1. Click **"Auto Proxies"** (downloads ~200 proxies)
2. Check ✅ **"Deep Scan"** (validates findings)
3. Enter one of these targets:
   - `hackerone.com`
   - `bugcrowd.com`
   - `testhtml5.vulnweb.com`
   - `yourownsite.com`
4. Click **"Start"**
5. Watch results appear in real-time!

---

## Example 6: Scan Your Own Website
```powershell
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"
python main.py --target yourdomain.com
```
**Replace `yourdomain.com` with YOUR actual domain**

---

## Example 7: With Proxies (Avoid Google Blocking)
```powershell
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"

# Create proxy file
echo "123.45.67.89:8080" > proxies.txt

# Run with proxies
python main.py --target hackerone.com --proxy-file proxies.txt
```

---

## Example 8: Bug Bounty Targets (All Legal)

These companies PAY you for finding vulnerabilities:

```powershell
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"

# Choose any of these:
python main.py --target hackerone.com
python main.py --target bugcrowd.com
python main.py --target intigriti.com
python main.py --target google.com       # Google VRP
python main.py --target microsoft.com    # MSRC
python main.py --target tesla.com        # Tesla Bug Bounty
python main.py --target github.com       # GitHub Security
```

---

## 📊 What Each Scan Does:

For each target, the scanner will:
1. **Run 28 different Google dorks** like:
   - `site:target.com filetype:env`
   - `site:target.com inurl:admin`
   - `site:target.com filetype:sql`
   - `site:target.com intext:"password"`
   
2. **Search for 8 vulnerability categories:**
   - Exposed .env files
   - Admin panels
   - Database dumps
   - API keys
   - Directory listings
   - Sensitive logs
   - Private keys
   - Config files

3. **Save results to:**
   ```
   output/
   └── [target]/
       ├── result/
       │   ├── exposed_env.txt
       │   ├── admin_panels.txt
       │   └── ...
       └── log.txt
   ```

---

## ⚡ Quick Start (Copy This Whole Block):

```powershell
# Navigate to project
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"

# Option 1: GUI mode (easiest)
python main.py

# Option 2: Quick CLI scan
python main.py --target hackerone.com

# Option 3: Demo mode (safe test)
python quick_demo_scan.py
```

---

## 🎓 Results You Might Find:

### Example Finding:
```
Category: exposed_env
Title: .env file in web root
Link: https://target.com/.env
Dork: inurl:/.env

If Deep Scan enabled:
Status: CRITICAL: DB Password Found!
```

### Example Output File (exposed_env.txt):
```
Title: Database Configuration Exposed
Link: https://example.com/config/.env
Dork: filetype:env
----------------------------------------
Title: Environment Variables
Link: https://example.com/backup/.env.bak
Dork: inurl:/.env
----------------------------------------
```

---

## 💰 Bug Bounty Tip:

If you find real vulnerabilities:
1. **Don't exploit** - just document
2. **Report to:** security@company.com or their bug bounty platform
3. **Get paid!** Companies pay $100-$10,000+ for real findings

---

## ⚠️ Remember:

✅ **DO scan:**
- Your own websites
- Bug bounty programs
- Sites with permission
- Test sites like testhtml5.vulnweb.com

❌ **DON'T scan:**
- Random sites without permission
- Government sites (.gov) without authorization
- Banks without permission
- Schools without permission

---

**Ready to start? Run this now:**
```powershell
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"
python main.py --target hackerone.com
```
