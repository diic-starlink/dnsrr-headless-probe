import os
import sys
import json
from datetime import datetime, timezone
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import browsers

URL = os.getenv("MEASUREMENT_URL", "https://dns.diic-hpi.org")
TIMEOUT = int(os.getenv("MEASUREMENT_TIMEOUT", "900"))
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "output")


def record_run(entry):
    """Append one JSON line per run so each measurement's browser is traceable."""
    try:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        with open(os.path.join(OUTPUT_DIR, "runs.jsonl"), "a") as f:
            f.write(json.dumps(entry) + "\n")
    except OSError as e:
        print(f"Could not write run record: {e}", file=sys.stderr)


def install_console_hook(driver):
    driver.execute_script("""
        if (!window.__seleniumConsoleLogs) {
            window.__seleniumConsoleLogs = [];

            const originalLog = console.log;

            console.log = function (...args) {
                const msg = args.map(String).join(" ");
                window.__seleniumConsoleLogs.push(msg);
                originalLog.apply(console, args);
            };
        }
    """)


def wait_for_console_message(driver, message, timeout):
    WebDriverWait(driver, timeout, poll_frequency=0.5).until(
        lambda d: d.execute_script(
            """
            return window.__seleniumConsoleLogs &&
                   window.__seleniumConsoleLogs.includes(arguments[0]);
            """,
            message,
        )
    )


def click_opt_in(driver):
    xpath = (
        "//*["
        "self::button or "
        "self::label or "
        "@role='button' or "
        "@role='checkbox' or "
        "@role='switch'"
        "]["
        "contains(translate(normalize-space(.),"
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),"
        "'opt-in')"
        " or "
        "contains(translate(normalize-space(.),"
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),"
        "'opt in')"
        " or "
        "contains(translate(normalize-space(.),"
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),"
        "'anonymized')"
        "]"
    )

    element = WebDriverWait(driver, 30).until(
        EC.element_to_be_clickable((By.XPATH, xpath))
    )

    element.click()


def click_start_measurement(driver):
    xpath = (
        "//*["
        "self::button or @role='button'"
        "]["
        "contains(translate(normalize-space(.),"
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),"
        "'start measurement')"
        "]"
    )

    button = WebDriverWait(driver, 30).until(
        EC.element_to_be_clickable((By.XPATH, xpath))
    )

    button.click()


def main():
    browser, version = browsers.choose_browser(browsers.make_rng())
    print(f"Selected browser: {browser} {version}")

    run = {
        "started_at": datetime.now(timezone.utc).isoformat(),
        "browser": browser,
        "requested_version": version,
        "result": "error",
    }
    driver = None

    try:
        driver = browsers.create_driver(browser, version)
        run["browser_version"] = driver.capabilities.get("browserVersion")
        run["user_agent"] = driver.execute_script("return navigator.userAgent")
        print(f"Running {browser} {run['browser_version']} ({run['user_agent']})")

        print(f"Opening {URL}")

        driver.get(URL)

        WebDriverWait(driver, 30).until(
            lambda d: d.execute_script(
                "return document.readyState"
            ) == "complete"
        )

        install_console_hook(driver)

        print("Clicking Opt-In...")
        click_opt_in(driver)

        print("Clicking Start Measurement...")
        click_start_measurement(driver)

        print("Waiting for measurement to start...")

        wait_for_console_message(
            driver,
            "[STATUS] Measurement started",
            30,
        )

        print("Measurement started.")

        print("Waiting for measurement to finish...")

        wait_for_console_message(
            driver,
            "[STATUS] Measurement Finished",
            TIMEOUT,
        )

        print("Measurement finished successfully.")
        run["result"] = "finished"

    except TimeoutException as e:
        run["result"] = "timeout"
        print(f"Timeout: {e}", file=sys.stderr)
        sys.exit(1)

    finally:
        if driver is not None:
            driver.quit()
        run["ended_at"] = datetime.now(timezone.utc).isoformat()
        record_run(run)


if __name__ == "__main__":
    main()
