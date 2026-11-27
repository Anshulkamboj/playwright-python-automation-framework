import base64
import logging
import re
from pathlib import Path
from uuid import uuid4
from urllib.parse import urlsplit

import allure
import pytest
import pytest_asyncio
import yaml
from playwright.async_api import async_playwright
from pytest_html import extras

ARTIFACTS_DIR = Path("artifacts")
ARTIFACTS_DIR.mkdir(exist_ok=True)


# Third-party advertisement domains
AD_REQUEST_PATTERN = re.compile(
    r"^https?://(?:[a-z0-9-]+\.)*"
    r"(?:googlesyndication\.com|doubleclick\.net|"
    r"googleadservices\.com|adtrafficquality\.google)"
    r"(?::\d+)?(?:[/?#]|$)",
    re.IGNORECASE,
)


async def block_ad_request(route):
    """Block third-party advertisement requests."""
    await route.abort()


@pytest.fixture
def logger(request):
    return logging.getLogger(request.node.name)


def pytest_addoption(parser):
    parser.addoption(
        "--env",
        action="store",
        default="qa",
        choices=["dev", "qa", "stage", "prod"],
        help="Environment to run tests against",
    )


@pytest.fixture(scope="session")
def config(request):
    env = request.config.getoption("--env")
    config_path = Path(__file__).parent / "resources" / "configs" / f"{env}.yaml"

    with config_path.open(encoding="utf-8") as file:
        return yaml.safe_load(file)


def has_failed(item):
    return any(
        getattr(item, f"rep_{phase}", None) is not None
        and getattr(item, f"rep_{phase}").failed
        for phase in ("setup", "call", "teardown")
    )


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    # Make the outcome available to fixture teardown.
    setattr(item, f"rep_{report.when}", report)

    if report.when != "teardown" or not has_failed(item):
        return

    # Evidence is available after context teardown.
    report.extras = getattr(report, "extras", [])

    screenshot_path = getattr(item, "screenshot_path", None)
    video_path = getattr(item, "video_path", None)
    trace_path = getattr(item, "trace_path", None)

    # Embed screenshot bytes in the HTML report.
    if screenshot_path and Path(screenshot_path).is_file():
        try:
            screenshot_bytes = Path(screenshot_path).read_bytes()
            encoded = base64.b64encode(screenshot_bytes).decode("ascii")

            report.extras.append(extras.png(encoded, name="Screenshot"))

            allure.attach(
                screenshot_bytes,
                name="Failure screenshot",
                attachment_type=allure.attachment_type.PNG,
            )

        except Exception:
            logging.exception("Unable to attach failure screenshot")

    # Attach video and trace evidence.
    for path, name, mime_type, extension in (
        (video_path, "Video", "video/webm", "webm"),
        (trace_path, "Trace", "application/zip", "zip"),
    ):
        if path and Path(path).is_file():
            try:
                report.extras.append(
                    extras.url(
                        Path(path).resolve().as_uri(),
                        name=name,
                    )
                )

                allure.attach.file(
                    str(path),
                    name=name,
                    attachment_type=mime_type,
                    extension=extension,
                )

            except Exception:
                logging.exception("Unable to attach %s", name)

    # Attach captured execution logs.
    if report.caplog:
        try:
            allure.attach(
                report.caplog,
                name="Execution logs",
                attachment_type=allure.attachment_type.TEXT,
            )

        except Exception:
            logging.exception("Unable to attach execution logs")


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def async_browser(browser_name):
    """Reuse a browser per worker and browser parameter."""

    async with async_playwright() as p:
        selected_browser = getattr(p, browser_name)
        browser = await selected_browser.launch(headless=True)

        try:
            yield browser
        finally:
            await browser.close()


@pytest_asyncio.fixture(scope="function", loop_scope="session")
async def page(request, async_browser, config, logger):
    """Create an independent context and retain evidence on failure."""

    # Generate unique artifact directory names.
    safe_name = re.sub(
        r"[^A-Za-z0-9_.-]",
        "_",
        request.node.name,
    )[:80]

    evidence_dir = ARTIFACTS_DIR / f"{safe_name}-{uuid4().hex}"
    evidence_dir.mkdir(parents=True, exist_ok=True)

    context = await async_browser.new_context(
        base_url=config["base_url"],
        record_video_dir=str(evidence_dir),
    )

    current_page = None
    video = None
    tracing_started = False
    setup_failed = False

    try:
        try:
            # Block advertisements only for the public practice application.
            if urlsplit(config["base_url"]).hostname == ("practice.expandtesting.com"):
                await context.route(
                    AD_REQUEST_PATTERN,
                    block_ad_request,
                )

                logger.info("Third-party advertisement blocking enabled")

            current_page = await context.new_page()
            video = current_page.video

            await context.tracing.start(
                screenshots=True,
                snapshots=True,
                sources=True,
            )

            tracing_started = True

        except BaseException:
            setup_failed = True
            raise

        yield current_page

    finally:
        test_failed = setup_failed or has_failed(request.node)

        try:
            if test_failed and current_page is not None:

                screenshot_path = evidence_dir / "screenshot.png"

                try:
                    await current_page.screenshot(
                        path=str(screenshot_path),
                        full_page=True,
                        timeout=5000,
                    )

                    request.node.screenshot_path = str(screenshot_path)

                except Exception:
                    logger.exception("Unable to capture failure screenshot")

            if tracing_started:
                try:
                    if test_failed:

                        trace_path = evidence_dir / "trace.zip"

                        await context.tracing.stop(path=str(trace_path))

                        request.node.trace_path = str(trace_path)

                    else:
                        await context.tracing.stop()

                except Exception:
                    logger.exception("Unable to stop or save Playwright trace")

        finally:
            # A video is finalized when the context is closed.
            await context.close()

        if video is not None:
            try:
                if test_failed:
                    request.node.video_path = str(await video.path())
                else:
                    await video.delete()

            except Exception:
                logger.exception("Unable to retain or remove video")

        if not test_failed:
            try:
                evidence_dir.rmdir()

            except OSError:
                pass
