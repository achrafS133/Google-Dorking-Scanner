# Safe Legal Targets for Testing Google Dorking Scanner

## ⚠️ IMPORTANT: Only Use Legal Targets!

### Safe Targets for Demonstration:

1. **Your Own Domains**
   - Any website YOU own
   - Your company's domain (with permission)

2. **Bug Bounty Programs** (These INVITE security testing):
   - hackerone.com
   - bugcrowd.com  
   - intigriti.com
   - synack.com

3. **Intentionally Vulnerable Sites** (Created for Practice):
   - testhtml5.vulnweb.com
   - demo.testfire.net
   - dvwa.co.uk (if they have a live instance)

4. **Major Tech Companies with Bug Bounty**:
   - google.com (Google VRP)
   - microsoft.com (Microsoft Security Response Center)
   - github.com (GitHub Bug Bounty)
   - tesla.com (Tesla Bug Bounty)

### Example Scans:

## Example 1: Test on HackerOne (They welcome security research)
```bash
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"
python main.py --target hackerone.com
```

## Example 2: Test HTML5 Demo Site
```bash
python main.py --target testhtml5.vulnweb.com
```

## Example 3: Test on Your Own Site
```bash
python main.py --target yourdomain.com
```

### ⚠️ Legal Protection Tips:

1. **Read Bug Bounty Rules** - Each program has specific rules
2. **Don't DoS/DDoS** - Our scanner is already gentle (3-7s delays)
3. **Report Findings** - Don't exploit, just report
4. **Get Permission** - For corporate sites, get written permission

### What NOT to Do:

❌ Don't scan random websites without permission
❌ Don't scan government sites (.gov) without authorization
❌ Don't scan financial institutions without permission
❌ Don't use for malicious purposes

### Recommended First Test:

Use this public test site that's DESIGNED to be scanned:
```bash
python main.py --target testhtml5.vulnweb.com
```
