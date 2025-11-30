# Google Dorking Scanner

A powerful, Python-based tool to automate Google Dorking for security assessments. This tool helps security professionals identify exposed sensitive information, misconfigurations, and vulnerabilities on target domains.

## Features

- **Automated Scanning**: Queries Google using a curated list of dorks (GHDB categories).
- **Anti-Blocking**: Implements random user-agent rotation and request delays to minimize CAPTCHAs.
- **Multiple Interfaces**:
  - **CLI**: Fast, scriptable command-line interface.
  - **GUI**: User-friendly graphical interface with tree view and result management.
- **Export Options**: Save results to JSON, CSV, or TXT.
- **Categories**: Scans for:
  - Exposed .env files
  - Admin panels
  - Sensitive logs
  - Database dumps
  - Directory listings
  - Public credentials

## Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/achrafS133/Google_Dorking_Scanner.git
   cd Google_Dorking_Scanner
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### CLI Mode
Run the scanner from the command line:

```bash
# Basic scan
python main.py --target example.com

# Use a proxy
python main.py --target example.com --proxy http://127.0.0.1:8080
```

### GUI Mode
Launch the graphical interface:

```bash
python main.py --gui
```
Or simply:
```bash
python main.py
```
(If no arguments are provided, the GUI launches by default).

## Disclaimer & Ethical Guidelines

> [!WARNING]
> **Legal Warning**: This tool is intended for **educational purposes** and **authorized security testing** only.

1. **Authorization**: Do not scan targets you do not own or have explicit permission to test.
2. **Google TOS**: Automated scraping of Google Search results violates their Terms of Service. This tool uses anti-blocking techniques, but excessive use may lead to IP bans.
3. **Responsibility**: The authors are not responsible for any misuse or damage caused by this tool.

## Project Structure

```
Google_Dorking_Scanner/
├── main.py              # Entry point
├── requirements.txt     # Dependencies
├── component/
│   ├── scanner.py       # Main scanner logic
│   ├── google_api.py    # Google Custom Search API
│   └── validator.py     # Vulnerability validator
├── data/
│   └── dorks.py         # Dork definitions & categories
├── ui/
│   └── gui.py           # PySide6 GUI (Dark mode)
├── utility/
│   ├── utils.py         # Helpers (Logging, Export)
│   └── proxy_manager.py # Proxy rotation & auto-fetch
├── src/                 # Legacy components (still functional)
│   ├── core.py
│   ├── dorks.py
│   └── utils.py
├── output/              # Results
└── logs/                # Scan logs
```

## Future Improvements

- **Google API Integration**: Support for Google Custom Search JSON API to avoid scraping bans.
- **Deep Scanning**: Automatically visit found links and validate content (e.g., check if a .env file is actually readable).
- **More Dorks**: Expand the database with more GHDB entries.
- **Tor Support**: Native integration with Tor for anonymity.
