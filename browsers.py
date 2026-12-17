"""Random browser/version selection and driver creation.

Each run picks a browser (Firefox or Chrome) and a major version from the
most recent releases. Selenium Manager (bundled with Selenium) downloads the
matching browser build and driver on demand and caches them in
~/.cache/selenium, so the image does not ship any fixed browser.

Environment overrides:
  BROWSER            firefox | chrome            (default: random)
  BROWSER_VERSION    major version, e.g. 150     (default: random)
  BROWSER_VERSIONS   number of recent majors to pick from (default: 10)
  RANDOM_SEED        seed for reproducible picks (default: unseeded)
"""

import json
import os
import random
import urllib.request

BROWSERS = ("firefox", "chrome")

# Where the current stable major of each browser is looked up.
FIREFOX_VERSIONS_URL = "https://product-details.mozilla.org/1.0/firefox_versions.json"
CHROME_VERSIONS_URL = (
    "https://googlechromelabs.github.io/chrome-for-testing/"
    "last-known-good-versions.json"
)

# Oldest majors Selenium Manager can download for each browser:
# Chrome for Testing starts at 113; Firefox is bounded so that a
# still-supported geckodriver exists.
MIN_MAJOR = {"firefox": 115, "chrome": 113}


def _fetch_json(url):
    with urllib.request.urlopen(url, timeout=15) as resp:
        return json.load(resp)


def latest_major(browser):
    if browser == "firefox":
        version = _fetch_json(FIREFOX_VERSIONS_URL)["LATEST_FIREFOX_VERSION"]
    else:
        version = _fetch_json(CHROME_VERSIONS_URL)["channels"]["Stable"]["version"]
    return int(version.split(".")[0])


def choose_browser(rng):
    browser = os.getenv("BROWSER", "").strip().lower() or rng.choice(BROWSERS)
    if browser not in BROWSERS:
        raise SystemExit(f"Unsupported BROWSER={browser!r}; use one of {BROWSERS}")

    version = os.getenv("BROWSER_VERSION", "").strip()
    if version:
        return browser, version

    window = int(os.getenv("BROWSER_VERSIONS", "10"))
    try:
        newest = latest_major(browser)
    except Exception as e:  # network hiccup: fall back to the stable channel
        print(f"Could not look up latest {browser} version ({e}); using stable")
        return browser, "stable"

    oldest = max(MIN_MAJOR[browser], newest - window + 1)
    return browser, str(rng.randint(oldest, newest))


def create_driver(browser, version):
    from selenium import webdriver

    if browser == "firefox":
        options = webdriver.FirefoxOptions()
        options.add_argument("-headless")
        options.browser_version = version
        return webdriver.Firefox(options=options)

    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")  # container runs as root
    options.add_argument("--disable-dev-shm-usage")
    options.browser_version = version
    return webdriver.Chrome(options=options)


def make_rng():
    seed = os.getenv("RANDOM_SEED")
    return random.Random(seed) if seed else random.SystemRandom()
