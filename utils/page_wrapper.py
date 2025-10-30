import allure
import logging
from utils.allure_formatter import AllureFormatter
from utils.config import STEP_SCREENSHOTS


def log_step(message):
    logging.info(f"[STEP] {message}")
    return allure.step(message)


class PageWrapper:
    def __init__(self, page):
        self._page = page
        self._parent_page = None
        self._captured_new_page = None

    def goto(self, url, **kwargs):
        with log_step(f"Open the page: {url}"):
            result = self._page.goto(url, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Opened page: {url}")
            return result

    def click(self, selector, **kwargs):
        with log_step(f"Click on element with selector: '{selector}'"):
            result = self._page.click(selector, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Clicked element: {selector}")
            return result

    def fill(self, selector, value, **kwargs):
        with log_step(f"Fill input '{selector}' with value: '{value}'"):
            result = self._page.fill(selector, value, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Filled input: {selector}")
            return result

    def type(self, selector, text, **kwargs):
        with log_step(f"Type text '{text}' into input '{selector}'"):
            result = self._page.type(selector, text, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Typed in: {selector}")
            return result

    def check(self, selector, **kwargs):
        with log_step(f"Check the checkbox/radio button: '{selector}'"):
            result = self._page.check(selector, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Checked: {selector}")
            return result

    def uncheck(self, selector, **kwargs):
        with log_step(f"Uncheck the checkbox/radio button: '{selector}'"):
            result = self._page.uncheck(selector, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Unchecked: {selector}")
            return result

    def select_option(self, selector, value, **kwargs):
        with log_step(f"Select option '{value}' from dropdown '{selector}'"):
            result = self._page.select_option(selector, value, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Selected option: {value} in {selector}")
            return result

    def hover(self, selector, **kwargs):
        with log_step(f"Hover over element: '{selector}'"):
            result = self._page.hover(selector, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Hovered: {selector}")
            return result

    def press(self, selector, key, **kwargs):
        with log_step(f"Press key '{key}' on element '{selector}'"):
            result = self._page.press(selector, key, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Pressed key: {key} on {selector}")
            return result

    def click_coordinates(self, x, y, **kwargs):
        """Click on specific coordinates on the page.

        Args:
            x (int): X coordinate
            y (int): Y coordinate
            **kwargs: Additional Playwright mouse click options
        """
        with log_step(f"Click on coordinates: ({x}, {y})"):
            result = self._page.mouse.click(x, y, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Clicked coordinates: ({x}, {y})")
            return result

    def click_coordinates_from_string(self, coord_string, **kwargs):
        """Click on coordinates parsed from a string like '200,300'.

        Args:
            coord_string (str): Coordinates in format "x,y" (e.g., "200,300")
            **kwargs: Additional Playwright mouse click options
        """
        with log_step(f"Parse and click coordinates from string: '{coord_string}'"):
            try:
                x, y = map(int, coord_string.split(","))
                return self.click_coordinates(x, y, **kwargs)
            except (ValueError, AttributeError) as e:
                error_msg = f"Invalid coordinate format: '{coord_string}'. Expected format: 'x,y' (e.g., '200,300')"
                log_step(f"Error: {error_msg}")
                raise ValueError(error_msg) from e

    def reload(self, **kwargs):
        with log_step("Reload the current page"):
            result = self._page.reload(**kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name="Reloaded page")
            return result

    def screenshot(self, **kwargs):
        with log_step("Take a manual screenshot of the page"):
            result = self._page.screenshot(**kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name="Manual Screenshot")
            return result

    def close(self, **kwargs):
        with log_step("Close the current page"):
            return self._page.close(**kwargs)

    def evaluate(self, expression, **kwargs):
        with log_step(f"Evaluate JavaScript expression: {expression}"):
            result = self._page.evaluate(expression, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Evaluated JS: {expression}")
            return result

    def wait_for_selector(self, selector, **kwargs):
        with log_step(f"Wait for element to appear: '{selector}'"):
            return self._page.wait_for_selector(selector, **kwargs)

    def wait_for_url(self, url, **kwargs):
        with log_step(f"Wait for page URL to be: {url}"):
            return self._page.wait_for_url(url, **kwargs)

    def set_viewport_size(self, size):
        with log_step(f"Set browser viewport size to: {size}"):
            return self._page.set_viewport_size(size)

    def wait_for_timeout(self, timeout):
        with log_step(f"Wait for {timeout} milliseconds"):
            return self._page.wait_for_timeout(timeout)

    def __getattr__(self, item):
        return getattr(self._page, item)

    def click_and_switch_to_new_tab(self, selector, wait_until="load", **kwargs):
        """
        Click an element that opens a new tab and switch to it.
        This uses the proper Playwright pattern with context.expect_page().
        Args:
            selector (str): The selector of the element to click
            wait_until (str): The load state to wait for (default: "load")
            **kwargs: Additional click options
        Returns:
            None: Switches the current PageWrapper to work on the new tab
        """
        with log_step(f"Click '{selector}' and switch to new tab"):
            with self._page.context.expect_page() as new_page_info:
                self._page.click(selector, **kwargs)

            new_page = new_page_info.value
            new_page.wait_for_load_state(wait_until)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    new_page, name=f"Clicked {selector} and switched to new tab")

            # Store current page as parent and switch to new page
            self._parent_page = self._page
            self._page = new_page

    def switch_to_parent(self):
        """
        Switch back to the parent tab/window.
        Returns:
            None: Switches the current PageWrapper back to the parent tab
        """
        if self._parent_page is None:
            raise RuntimeError(
                "No parent page available. switch_to_new_tab() must be called first.")

        with log_step("Switch back to parent tab/window"):
            self._page = self._parent_page
            self._parent_page = None
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name="Switched back to parent tab/window")

    def text_content(self, selector, **kwargs):
        with log_step(f"Get text content from element: '{selector}'"):
            result = self._page.text_content(selector, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Got text content from: {selector}")
            return result

    # Navigation methods
    def go_back(self, **kwargs):
        """Navigate to the previous page in history."""
        with log_step("Navigate to previous page in history"):
            result = self._page.go_back(**kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name="Navigated back in history")
            return result

    def go_forward(self, **kwargs):
        """Navigate to the next page in history."""
        with log_step("Navigate to next page in history"):
            result = self._page.go_forward(**kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name="Navigated forward in history")
            return result

    def bring_to_front(self):
        """Bring page to front (activate tab)."""
        with log_step("Bring page to front (activate tab)"):
            result = self._page.bring_to_front()
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name="Brought page to front")
            return result

    # Content & DOM methods
    def content(self):
        """Get the full HTML content of the page."""
        with log_step("Get full HTML content of the page"):
            result = self._page.content()
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name="Got page HTML content")
            return result

    def title(self):
        """Get the page title."""
        with log_step("Get page title"):
            result = self._page.title()
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Got page title: {result}")
            return result

    def inner_html(self, selector, **kwargs):
        """Get innerHTML of element."""
        with log_step(f"Get innerHTML of element: '{selector}'"):
            result = self._page.inner_html(selector, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Got innerHTML from: {selector}")
            return result

    def inner_text(self, selector, **kwargs):
        """Get innerText of element."""
        with log_step(f"Get innerText of element: '{selector}'"):
            result = self._page.inner_text(selector, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Got innerText from: {selector}")
            return result

    def get_attribute(self, selector, name, **kwargs):
        """Get element attribute value."""
        with log_step(f"Get attribute '{name}' from element: '{selector}'"):
            result = self._page.get_attribute(selector, name, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Got attribute {name} from: {selector}")
            return result

    # Visibility & State Checks
    def is_visible(self, selector, **kwargs):
        """Check if element is visible."""
        with log_step(f"Check if element is visible: '{selector}'"):
            result = self._page.is_visible(selector, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Checked visibility of: {selector} (result: {result})")
            return result

    def is_hidden(self, selector, **kwargs):
        """Check if element is hidden."""
        with log_step(f"Check if element is hidden: '{selector}'"):
            result = self._page.is_hidden(selector, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Checked if hidden: {selector} (result: {result})")
            return result

    def is_enabled(self, selector, **kwargs):
        """Check if element is enabled."""
        with log_step(f"Check if element is enabled: '{selector}'"):
            result = self._page.is_enabled(selector, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Checked if enabled: {selector} (result: {result})")
            return result

    def is_disabled(self, selector, **kwargs):
        """Check if element is disabled."""
        with log_step(f"Check if element is disabled: '{selector}'"):
            result = self._page.is_disabled(selector, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Checked if disabled: {selector} (result: {result})")
            return result

    def is_checked(self, selector, **kwargs):
        """Check if checkbox/radio is checked."""
        with log_step(f"Check if element is checked: '{selector}'"):
            result = self._page.is_checked(selector, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Checked if checked: {selector} (result: {result})")
            return result

    def is_editable(self, selector, **kwargs):
        """Check if element is editable."""
        with log_step(f"Check if element is editable: '{selector}'"):
            result = self._page.is_editable(selector, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Checked if editable: {selector} (result: {result})")
            return result

    # Interaction methods
    def dblclick(self, selector, **kwargs):
        """Double-click an element."""
        with log_step(f"Double-click on element: '{selector}'"):
            result = self._page.dblclick(selector, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Double-clicked: {selector}")
            return result

    def tap(self, selector, **kwargs):
        """Tap an element (mobile)."""
        with log_step(f"Tap on element: '{selector}'"):
            result = self._page.tap(selector, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Tapped: {selector}")
            return result

    def drag_and_drop(self, source, target, **kwargs):
        """Drag and drop between elements."""
        with log_step(f"Drag and drop from '{source}' to '{target}'"):
            result = self._page.drag_and_drop(source, target, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Dragged from {source} to {target}")
            return result

    def focus(self, selector, **kwargs):
        """Focus an element."""
        with log_step(f"Focus on element: '{selector}'"):
            result = self._page.focus(selector, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Focused: {selector}")
            return result

    def set_input_files(self, selector, files, **kwargs):
        """Upload files to input element."""
        with log_step(f"Upload files to input: '{selector}' - files: {files}"):
            result = self._page.set_input_files(selector, files, **kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Uploaded files to: {selector}")
            return result

    # Advanced methods
    def pdf(self, **kwargs):
        """Generate PDF of the page."""
        with log_step("Generate PDF of the page"):
            result = self._page.pdf(**kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name="Generated PDF")
            return result

    def locator(self, selector, **kwargs):
        """Get a locator object (modern approach)."""
        with log_step(f"Get locator for: '{selector}'"):
            return self._page.locator(selector, **kwargs)

    def get_by_text(self, text, **kwargs):
        """Modern locator by text."""
        with log_step(f"Get element by text: '{text}'"):
            return self._page.get_by_text(text, **kwargs)

    def get_by_role(self, role, **kwargs):
        """Modern locator by ARIA role."""
        with log_step(f"Get element by role: '{role}'"):
            return self._page.get_by_role(role, **kwargs)

    def get_by_label(self, text, **kwargs):
        """Modern locator by label."""
        with log_step(f"Get element by label: '{text}'"):
            return self._page.get_by_label(text, **kwargs)

    def get_by_placeholder(self, text, **kwargs):
        """Modern locator by placeholder."""
        with log_step(f"Get element by placeholder: '{text}'"):
            return self._page.get_by_placeholder(text, **kwargs)

    def get_by_alt_text(self, text, **kwargs):
        """Modern locator by alt text."""
        with log_step(f"Get element by alt text: '{text}'"):
            return self._page.get_by_alt_text(text, **kwargs)

    def get_by_title(self, text, **kwargs):
        """Modern locator by title."""
        with log_step(f"Get element by title: '{text}'"):
            return self._page.get_by_title(text, **kwargs)

    def get_by_test_id(self, test_id, **kwargs):
        """Modern locator by test ID."""
        with log_step(f"Get element by test ID: '{test_id}'"):
            return self._page.get_by_test_id(test_id, **kwargs)

    def frame_locator(self, selector):
        """Work with iframes."""
        with log_step(f"Get frame locator for: '{selector}'"):
            return self._page.frame_locator(selector)

    def pause(self):
        """Pause execution for debugging."""
        with log_step("Pause execution for debugging"):
            return self._page.pause()

    def emulate_media(self, **kwargs):
        """Emulate media type/color scheme."""
        with log_step(f"Emulate media with options: {kwargs}"):
            result = self._page.emulate_media(**kwargs)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Emulated media: {kwargs}")
            return result

    def set_extra_http_headers(self, headers):
        """Set custom HTTP headers."""
        with log_step(f"Set extra HTTP headers: {headers}"):
            return self._page.set_extra_http_headers(headers)

    # Iframe and Popup handling
    def switch_to_iframe(self, selector, **kwargs):
        """
        Switch to an iframe by selector.
        Returns a new PageWrapper for the iframe content.
        """
        with log_step(f"Switch to iframe: '{selector}'"):
            frame = self._page.frame_locator(selector)
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    self._page, name=f"Switched to iframe: {selector}")
            # Return a frame locator, not a page wrapper since frames work differently
            return frame

    def get_iframe_page(self, selector, **kwargs):
        """
        Get the page object for an iframe.
        Note: This is for iframes that contain a separate page context.
        """
        with log_step(f"Get iframe page for: '{selector}'"):
            frames = self._page.frames
            for frame in frames:
                # You would need to identify the correct frame based on your criteria
                # This is a basic implementation - you might need to customize based on your needs
                if frame.name == selector or frame.url.endswith(selector):
                    iframe_page = PageWrapper(frame)
                    if STEP_SCREENSHOTS:
                        AllureFormatter.attach_screenshot(
                            frame, name=f"Got iframe page: {selector}")
                    return iframe_page
            raise ValueError(f"Iframe not found with selector: {selector}")

    def expect_popup(self, **kwargs):
        """
        Context manager to handle popup windows.
        Usage: 
            with page.expect_popup() as popup_info:
                page.click("button_that_opens_popup")
            popup_page = PageWrapper(popup_info.value)
        """
        with log_step("Expect popup window"):
            return self._page.expect_popup(**kwargs)

    def switch_to_popup(self, trigger_action, **kwargs):
        """
        Click an element that opens a popup and switch to it.
        Args:
            trigger_action (callable): Function that triggers the popup (e.g., lambda: page.click("button"))
            **kwargs: Additional options for expect_popup
        Returns:
            PageWrapper: New PageWrapper for the popup
        """
        with log_step("Switch to popup window"):
            with self._page.expect_popup(**kwargs) as popup_info:
                trigger_action()

            popup_page = popup_info.value
            popup_page.wait_for_load_state("load")

            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(
                    popup_page, name="Switched to popup window")

            # Store current page as parent and return new PageWrapper for popup
            popup_wrapper = PageWrapper(popup_page)
            popup_wrapper._parent_page = self._page
            return popup_wrapper

    def get_all_pages(self):
        """Get all pages in the current browser context."""
        with log_step("Get all pages in browser context"):
            pages = self._page.context.pages
            return [PageWrapper(page) for page in pages]

    def wait_for_event(self, event, **kwargs):
        """Wait for a specific page event."""
        with log_step(f"Wait for page event: '{event}'"):
            return self._page.wait_for_event(event, **kwargs)

    def wait_for_function(self, expression, **kwargs):
        """Wait for JavaScript function to return truthy value."""
        with log_step(f"Wait for function: '{expression}'"):
            return self._page.wait_for_function(expression, **kwargs)

    def wait_for_load_state(self, state="load", **kwargs):
        """Wait for page to reach a specific load state."""
        with log_step(f"Wait for load state: '{state}'"):
            return self._page.wait_for_load_state(state, **kwargs)

    def route(self, url, handler, **kwargs):
        """Intercept and handle network requests."""
        with log_step(f"Setup route for URL pattern: '{url}'"):
            return self._page.route(url, handler, **kwargs)

    def unroute(self, url, handler=None):
        """Remove a route."""
        with log_step(f"Remove route for URL pattern: '{url}'"):
            return self._page.unroute(url, handler)

    def add_init_script(self, **kwargs):
        """Add script to be executed on page load."""
        with log_step("Add initialization script"):
            return self._page.add_init_script(**kwargs)

    def expose_function(self, name, callback):
        """Expose a function to the page context."""
        with log_step(f"Expose function '{name}' to page"):
            return self._page.expose_function(name, callback)

    def set_default_timeout(self, timeout):
        """Set default timeout for all operations."""
        with log_step(f"Set default timeout to: {timeout}ms"):
            return self._page.set_default_timeout(timeout)

    def set_default_navigation_timeout(self, timeout):
        """Set default navigation timeout."""
        with log_step(f"Set default navigation timeout to: {timeout}ms"):
            return self._page.set_default_navigation_timeout(timeout)
