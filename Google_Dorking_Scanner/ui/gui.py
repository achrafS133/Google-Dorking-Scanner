# ui/gui.py
import sys
import threading
import os
import json
import csv
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                               QHBoxLayout, QLabel, QLineEdit, QPushButton, 
                               QTextEdit, QTreeWidget, QTreeWidgetItem, QProgressBar,
                               QFileDialog, QMessageBox, QCheckBox, QInputDialog)
from PySide6.QtCore import Qt, Signal, QObject, Slot
from PySide6.QtGui import QColor, QPalette

from component.scanner import GoogleDorkScanner
from component.search_engines import DuckDuckGoSearchEngine, GoogleAPISearchEngine
from component.google_api import GoogleCustomSearchAPI
from data.dorks import get_dorks, DORKS_CATEGORIES
from utility.utils import setup_logger, save_result_file, save_queue, load_queue, load_proxies, sanitize_domain_for_path
from utility.proxy_manager import ProxyManager

# Dark Theme QSS
DARK_STYLESHEET = """
QMainWindow {
    background-color: #1e1e1e;
}
QWidget {
    background-color: #1e1e1e;
    color: #dcdcdc;
    font-family: 'Segoe UI', sans-serif;
    font-size: 14px;
}
QLineEdit {
    background-color: #2d2d2d;
    border: 1px solid #3e3e3e;
    border-radius: 4px;
    padding: 5px;
    color: #ffffff;
}
QPushButton {
    background-color: #007acc;
    color: white;
    border: none;
    border-radius: 4px;
    padding: 8px 16px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #0098ff;
}
QPushButton:disabled {
    background-color: #3e3e3e;
    color: #888888;
}
QTreeWidget {
    background-color: #252526;
    border: 1px solid #3e3e3e;
    color: #dcdcdc;
}
QTreeWidget::item:selected {
    background-color: #37373d;
}
QHeaderView::section {
    background-color: #333333;
    color: #dcdcdc;
    padding: 4px;
    border: 1px solid #3e3e3e;
}
QProgressBar {
    border: 1px solid #3e3e3e;
    border-radius: 4px;
    text-align: center;
}
QProgressBar::chunk {
    background-color: #007acc;
}
QTextEdit {
    background-color: #1e1e1e;
    border: 1px solid #3e3e3e;
    color: #00ff00;
    font-family: 'Consolas', monospace;
}
"""

class WorkerSignals(QObject):
    log = Signal(str)
    result = Signal(list)
    finished = Signal()
    progress = Signal(int)

class ScannerWorker(QObject):
    def __init__(self, target, dorks=None, deep_scan=False, use_api=False, categories=None, limit=None):
        super().__init__()
        self.target = target
        self.dorks = dorks
        self.deep_scan = deep_scan
        self.use_api = use_api
        self.categories = categories
        self.limit = limit
        self.scanner = None
        self.signals = WorkerSignals()
        self.is_running = True

    def run(self):
        class GuiLogger:
            def __init__(self, signal):
                self.signal = signal
            def info(self, msg): self.signal.emit(f"[INFO] {msg}")
            def warning(self, msg): self.signal.emit(f"[WARN] {msg}")
            def error(self, msg): self.signal.emit(f"[ERROR] {msg}")
            def debug(self, msg): pass

        logger = GuiLogger(self.signals.log)

        # Initialize search engine based on selection
        search_engine = None
        if self.use_api:
            api = GoogleCustomSearchAPI(logger)
            if not api.is_configured():
                self.signals.log.emit("[ERROR] Google API not configured. Use 'Setup API'.")
                self.signals.finished.emit()
                return
            search_engine = GoogleAPISearchEngine(logger, api)
        else:
            try:
                search_engine = DuckDuckGoSearchEngine(logger)
            except ImportError as e:
                self.signals.log.emit(f"[ERROR] {e}")
                self.signals.finished.emit()
                return

        self.scanner = GoogleDorkScanner(self.target, logger, search_engine, deep_scan=self.deep_scan)
        
        if not self.dorks:
            self.dorks = get_dorks(self.target)
            # Category filter
            if self.categories:
                wanted = {c.strip().lower() for c in self.categories.split(',') if c.strip()}
                self.dorks = [d for d in self.dorks if d.get('category', '').lower() in wanted]
            # Limit
            if isinstance(self.limit, int) and self.limit >= 0:
                self.dorks = self.dorks[:self.limit]
            
        total_dorks = len(self.dorks)
        remaining_dorks = self.dorks.copy()
        
        def result_callback(new_results):
            self.signals.result.emit(new_results)
            for item in new_results:
                save_result_file(item, self.target)

        for i, item in enumerate(self.dorks):
            if not self.is_running:
                break
            
            save_queue(remaining_dorks[i:], self.target)
            
            self.scanner.scan([item], callback=result_callback)
            self.signals.progress.emit(int(((i + 1) / total_dorks) * 100))
        
        self.signals.finished.emit()

    def stop(self):
        self.is_running = False
        if self.scanner:
            self.scanner.stop()

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Google Dorking Scanner Pro")
        self.resize(1200, 780)
        
        # Apply Dark Theme
        self.setStyleSheet(DARK_STYLESHEET)
        
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)
        
        # Top Bar
        self.top_layout = QHBoxLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Enter target domain (e.g., example.com)")
        
        self.deep_scan_cb = QCheckBox("Deep Scan")
        self.deep_scan_cb.setToolTip("Validate URLs for secrets (Slower)")
        
        self.use_api_cb = QCheckBox("Use API")
        self.use_api_cb.setToolTip("Use Google Custom Search API (100 free/day, never blocked)")

        self.categories_input = QLineEdit()
        self.categories_input.setPlaceholderText("Categories (e.g., exposed_env,admin_panels)")
        self.categories_input.setToolTip("Comma-separated category names. Use Setup > List Categories in CLI to see options.")

        self.limit_input = QLineEdit()
        self.limit_input.setPlaceholderText("Limit (e.g., 10)")
        self.limit_input.setFixedWidth(100)
        self.limit_input.setToolTip("Limit total number of dorks to scan")

        self.export_cb = QCheckBox("Export JSON/CSV")
        self.export_cb.setChecked(True)
        
        self.api_setup_btn = QPushButton("Setup API")
        self.auto_proxy_btn = QPushButton("Auto Proxies")
        self.proxy_btn = QPushButton("Load Proxies")
        self.start_btn = QPushButton("Start")
        self.resume_btn = QPushButton("Resume")
        self.stop_btn = QPushButton("Stop")
        self.stop_btn.setEnabled(False)
        
        self.top_layout.addWidget(QLabel("Target:"))
        self.top_layout.addWidget(self.url_input)
        self.top_layout.addWidget(self.categories_input)
        self.top_layout.addWidget(self.limit_input)
        self.top_layout.addWidget(self.export_cb)
        self.top_layout.addWidget(self.deep_scan_cb)
        self.top_layout.addWidget(self.use_api_cb)
        self.top_layout.addWidget(self.api_setup_btn)
        self.top_layout.addWidget(self.auto_proxy_btn)
        self.top_layout.addWidget(self.proxy_btn)
        self.top_layout.addWidget(self.start_btn)
        self.top_layout.addWidget(self.resume_btn)
        self.top_layout.addWidget(self.stop_btn)
        
        self.layout.addLayout(self.top_layout)
        
        # Progress Bar
        self.progress_bar = QProgressBar()
        self.layout.addWidget(self.progress_bar)
        
        # Results Tree
        self.results_tree = QTreeWidget()
        self.results_tree.setHeaderLabels(["Status", "Category", "Title", "Link"])
        self.results_tree.setColumnWidth(0, 150)
        self.results_tree.setColumnWidth(1, 150)
        self.results_tree.setColumnWidth(2, 300)
        self.results_tree.itemDoubleClicked.connect(self.open_link)
        
        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setMaximumHeight(150)
        
        self.layout.addWidget(self.results_tree)
        self.layout.addWidget(QLabel("Logs:"))
        self.layout.addWidget(self.log_output)
        
        # Connections
        self.api_setup_btn.clicked.connect(self.setup_api)
        self.auto_proxy_btn.clicked.connect(self.fetch_auto_proxies)
        self.proxy_btn.clicked.connect(self.load_proxy_file)
        self.start_btn.clicked.connect(lambda: self.start_scan(resume=False))
        self.resume_btn.clicked.connect(lambda: self.start_scan(resume=True))
        self.stop_btn.clicked.connect(self.stop_scan)
        
        self.worker = None
        self.worker_thread = None
        self.proxies = []
        self.enable_export = True

    def setup_api(self):
        api_key, ok1 = QInputDialog.getText(self, "API Setup", "Enter your Google API Key:")
        if not ok1 or not api_key:
            return
        
        cx, ok2 = QInputDialog.getText(self, "API Setup", "Enter your Custom Search Engine ID (CX):")
        if not ok2 or not cx:
            return
        
        from component.google_api import GoogleCustomSearchAPI
        api = GoogleCustomSearchAPI(None)
        if api.save_config(api_key.strip(), cx.strip()):
            QMessageBox.information(self, "Success", "API saved! Enable 'Use API' checkbox.")
        else:
            QMessageBox.critical(self, "Error", "Failed to save API credentials.")

    def fetch_auto_proxies(self):
        self.log_output.append("[INFO] Fetching proxies...")
        def fetch():
            pm = ProxyManager()
            count = pm.fetch_proxies()
            self.proxies = pm.proxies
            self.log_output.append(f"[INFO] Fetched {count} proxies!")
        threading.Thread(target=fetch, daemon=True).start()

    def load_proxy_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open Proxy List", "", "Text Files (*.txt)")
        if path:
            self.proxies = load_proxies(path)
            self.log_output.append(f"[INFO] Loaded {len(self.proxies)} proxies.")

    def start_scan(self, resume=False):
        target = self.url_input.text().strip()
        if not target:
            QMessageBox.warning(self, "Error", "Enter a target domain.")
            return
            
        self.results_tree.clear()
        self.log_output.clear()
        self.progress_bar.setValue(0)
        
        self.start_btn.setEnabled(False)
        self.resume_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        
        dorks_to_scan = None
        if resume:
            queue = load_queue(target)
            if queue:
                dorks_to_scan = queue
                self.log_output.append(f"[INFO] Resuming with {len(queue)} dorks...")
            else:
                self.log_output.append("[WARN] No saved queue. Starting fresh.")
        
        deep_scan = self.deep_scan_cb.isChecked()
        use_api = self.use_api_cb.isChecked()
        categories = self.categories_input.text().strip()
        limit_text = self.limit_input.text().strip()
        limit = None
        if limit_text.isdigit():
            try:
                limit = int(limit_text)
            except ValueError:
                limit = None
        self.enable_export = self.export_cb.isChecked()
        
        self.worker_thread = threading.Thread(target=self.run_worker, args=(target, dorks_to_scan, deep_scan, use_api, categories, limit))
        self.worker_thread.daemon = True
        self.worker_thread.start()

    def run_worker(self, target, dorks, deep_scan, use_api, categories, limit):
        self.worker = ScannerWorker(target, dorks=dorks, deep_scan=deep_scan, use_api=use_api, categories=categories, limit=limit)
        self.worker.signals.log.connect(self.append_log)
        self.worker.signals.result.connect(self.add_results)
        self.worker.signals.progress.connect(self.update_progress)
        self.worker.signals.finished.connect(self.scan_finished)
        self.worker.run()

    @Slot(str)
    def append_log(self, message):
        self.log_output.append(message)

    @Slot(list)
    def add_results(self, results):
        for item in results:
            status = item.get('status', 'Found')
            tree_item = QTreeWidgetItem([status, item['category'], item['title'], item['link']])
            
            if "CRITICAL" in status:
                tree_item.setForeground(0, QColor("#ff4444"))
            elif "Checked" in status:
                tree_item.setForeground(0, QColor("#00ff00"))
                
            self.results_tree.addTopLevelItem(tree_item)

    @Slot(int)
    def update_progress(self, value):
        self.progress_bar.setValue(value)

    @Slot()
    def scan_finished(self):
        self.start_btn.setEnabled(True)
        self.resume_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.append_log("Scan Finished.")

        # Export results if enabled
        try:
            if self.enable_export and self.worker and self.worker.scanner:
                all_results = getattr(self.worker.scanner, 'results', [])
                safe_domain = sanitize_domain_for_path(self.url_input.text().strip())
                result_dir = os.path.join("output", safe_domain, "result")
                os.makedirs(result_dir, exist_ok=True)

                json_path = os.path.join(result_dir, "results.json")
                with open(json_path, 'w', encoding='utf-8') as jf:
                    json.dump(all_results, jf, indent=2, ensure_ascii=False)

                csv_path = os.path.join(result_dir, "results.csv")
                fieldnames = ["category", "dork", "title", "link", "timestamp", "status"]
                with open(csv_path, 'w', newline='', encoding='utf-8') as cf:
                    writer = csv.DictWriter(cf, fieldnames=fieldnames)
                    writer.writeheader()
                    for row in all_results:
                        writer.writerow({k: row.get(k, "") for k in fieldnames})
                self.append_log("[INFO] Exported JSON and CSV to output/<target>/result/")
        except Exception as ex:
            self.append_log(f"[ERROR] Export failed: {ex}")

        QMessageBox.information(self, "Done", "Scan completed.")

    def stop_scan(self):
        if self.worker:
            self.worker.stop()
            self.append_log("Stopping...")

    def open_link(self, item, column):
        import webbrowser
        link = item.text(3)
        if link.startswith('http'):
            webbrowser.open(link)

def run_gui():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
