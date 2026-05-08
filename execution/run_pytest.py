import pytest
import os
import logging
import io
from contextlib import redirect_stdout, redirect_stderr
from graph.state import State
from execution.report_parser import parse_pytest_report

logger = logging.getLogger(__name__)

def execute_tests(state: State) -> State:
    """
    Node to execute the generated PyTest scripts programmatically.
    """
    logger.info("Executing Test Engine")

    # We write files in pytest_agent, but just to be sure we can read them from the directory
    test_dir = os.getenv("GENERATED_TESTS_DIR", "./generated_tests")
    reports_dir = os.getenv("REPORTS_DIR", "./reports")
    os.makedirs(reports_dir, exist_ok=True)

    report_file = os.path.join(reports_dir, "report.html")
    xml_file = os.path.join(reports_dir, "report.xml")

    # If no files exist in test_dir, we cannot run
    if not os.path.exists(test_dir) or not os.listdir(test_dir):
        logger.warning(f"No test files found in {test_dir}. Skipping execution.")
        return {
            "execution_status": "skipped",
            "execution_logs": "No tests to run.",
            "failed_tests": []
        }

    # Capture stdout and stderr
    stdout_capture = io.StringIO()
    stderr_capture = io.StringIO()

    # Pytest arguments
    pytest_args = [
        test_dir,
        f"--html={report_file}",
        "--self-contained-html",
        f"--junitxml={xml_file}",
        "-v"
    ]

    logger.info(f"Running pytest with args: {pytest_args}")

    exit_code = 0
    with redirect_stdout(stdout_capture), redirect_stderr(stderr_capture):
        try:
            # Run pytest inline
            exit_code = pytest.main(pytest_args)
        except Exception as e:
            logger.error(f"Error during pytest execution: {str(e)}")
            exit_code = -1
            stdout_capture.write(f"\nException: {str(e)}")

    logs = stdout_capture.getvalue() + "\n" + stderr_capture.getvalue()

    # Parse the XML report to get structured failure data
    failed_tests = parse_pytest_report(xml_file) if os.path.exists(xml_file) else []

    status = "success" if exit_code == 0 else "failed"

    logger.info(f"Pytest execution finished with status: {status}")

    return {
        "execution_status": status,
        "execution_logs": logs,
        "failed_tests": failed_tests
    }