import allure
from datetime import datetime
import os

class AllureFormatter:
    """
    Utility class for formatting, logging steps, attaching artifacts, and maintaining run history in Allure reports.
    """
    # Change history file and Allure output directory to output/report
    output_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../output/reports'))
    history_file = os.path.join(output_dir, 'allure_history.log')

    @staticmethod
    def log_step(step_name, page=None, attach_screenshot=True, details=None):
        """
        Log a step in Allure, optionally attach a screenshot and extra details.
        """
        with allure.step(step_name):
            if details:
                allure.attach(str(details), name=f"{step_name} details", attachment_type=allure.attachment_type.TEXT)
            if page and attach_screenshot:
                try:
                    AllureFormatter.attach_screenshot(page, name=f"{step_name} screenshot")
                except Exception as e:
                    allure.attach(str(e), name=f"{step_name} screenshot error", attachment_type=allure.attachment_type.TEXT)
            AllureFormatter._log_history(step_name, details)

    @staticmethod
    def attach_text(name, text):
        """Attach plain text to the Allure report."""
        allure.attach(text, name=name, attachment_type=allure.attachment_type.TEXT)

    @staticmethod
    def attach_html(name, html):
        """Attach HTML content to the Allure report."""
        allure.attach(html, name=name, attachment_type=allure.attachment_type.HTML)

    @staticmethod
    def attach_screenshot(page, name="screenshot"):
        """Attach a screenshot from a Playwright page to the Allure report."""
        try:
            screenshot = page.screenshot(full_page=True)
            allure.attach(screenshot, name=name, attachment_type=allure.attachment_type.PNG)
        except Exception as e:
            allure.attach(str(e), name=f"{name} error", attachment_type=allure.attachment_type.TEXT)

    @staticmethod
    def attach_file(file_path, name=None):
        """Attach a file to the Allure report."""
        with open(file_path, "rb") as f:
            allure.attach(f.read(), name=name or file_path, attachment_type=allure.attachment_type.TEXT)

    @staticmethod
    def _log_history(step_name, details=None):
        """
        Append step and timestamp to a persistent allure_history.log file in output/report.
        """
        try:
            os.makedirs(AllureFormatter.output_dir, exist_ok=True)
            with open(AllureFormatter.history_file, "a", encoding="utf-8") as f:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                line = f"[{timestamp}] STEP: {step_name}"
                if details:
                    line += f" | DETAILS: {details}"
                f.write(line + "\n")
        except Exception as e:
            # Optionally, print/log error but do not break test execution
            pass
        