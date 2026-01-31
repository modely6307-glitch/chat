import logging
from playwright.async_api import async_playwright

logger = logging.getLogger(__name__)

class BrowserManager:
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None

    async def start(self):
        """Starts the browser with remote debugging enabled."""
        if self.browser:
            return

        logger.info("Starting Playwright Browser...")
        self.playwright = await async_playwright().start()

        # Launch options for Docker environment and Remote Debugging
        self.browser = await self.playwright.chromium.launch(
            headless=True,
            args=[
                "--remote-debugging-port=9222",
                "--remote-debugging-address=0.0.0.0",
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--disable-gpu"
            ]
        )
        self.context = await self.browser.new_context()
        self.page = await self.context.new_page()
        logger.info("Browser started and listening on port 9222.")

    async def visit_page(self, url: str) -> str:
        """Visits a URL and returns the page title."""
        if not self.page:
            await self.start()

        logger.info(f"Visiting URL: {url}")
        try:
            await self.page.goto(url, timeout=30000)
            title = await self.page.title()
            return f"Successfully visited {url}. Page Title: {title}"
        except Exception as e:
            logger.error(f"Error visiting {url}: {e}")
            return f"Error visiting {url}: {str(e)}"

    async def take_screenshot(self) -> bytes:
        """Takes a screenshot of the current page."""
        if not self.page:
            return None
        return await self.page.screenshot()

    async def get_content(self) -> str:
        """Returns the text content of the page."""
        if not self.page:
            return ""
        # Simple extraction
        return await self.page.evaluate("document.body.innerText")

    async def close(self):
        """Closes the browser."""
        if self.browser:
            await self.browser.close()
            self.browser = None
        if self.playwright:
            await self.playwright.stop()
            self.playwright = None
