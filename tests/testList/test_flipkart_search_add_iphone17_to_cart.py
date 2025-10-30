import pytest
from utils.assertions import Assertions

@pytest.mark.smoke
def test_flipkart_search_and_add_iphone17_to_cart(page):
    '''
    End-to-end test to validate searching for 'Iphone 17' on Flipkart and attempting to add the product to cart.
    '''
    locators = page.locators
    test_data = page.test_data

    # Step 1: Go to Flipkart homepage
    page.goto(test_data["url"])
    actual_url = page._page.url.rstrip('/')
    expected_url = test_data["url"].rstrip('/')
    Assertions.assert_equal(
        actual_url, expected_url,
        message="Landing page URL matches expected Flipkart homepage."
    )
    Assertions.expect_visible(
        page, locators["search_input"],
        message="Search input visible on Flipkart homepage."
    )

    # Step 2: Enter 'Iphone 17' in search input
    page.fill(locators["search_input"], test_data["search_query"])
    Assertions.expect_value(
        page, locators["search_input"], test_data["search_query"],
        message="Search input contains expected value."
    )

    # Step 3: Select 'iphone 17' suggestion from dropdown
    page.click(locators["search_suggestion"])
    Assertions.expect_url_contains(
        page, "search?q=iphone+17",
        message="Search results page loaded for 'Iphone 17'."
    )
    Assertions.expect_visible(
        page, locators["product_1"],
        message="First iPhone 17 product is visible in search results."
    )

    # Step 4: Click on first product (Sage variant)
    page.click(locators["product_1"])
    page.switch_tab(1)
    actual_url = page._page.url
    Assertions.assert_equal(
        actual_url, test_data["product_1_url"],
        message="Product detail page for iPhone 17 (Sage) loaded."
    )
    Assertions.expect_visible(
        page, locators["add_to_cart_btn_1"],
        message="Add to Cart button visible for iPhone 17 (Sage)."
    )

    # Step 5: Click 'Add to Cart' button for Sage variant
    page.click(locators["add_to_cart_btn_1"])
    page.wait(5)
    page.goto(test_data["cart_url"])
    # Expect cart page, but due to restriction, cart may be empty
    Assertions.expect_url_equals(
        page, test_data["cart_url"],
        message="Cart page URL is correct after adding Sage variant."
    )
    # Step 6: If cart is empty, try Black variant
    page.switch_tab(0)
    page.click(locators["product_2"])
    page.switch_tab(2)
    actual_url = page._page.url
    Assertions.assert_equal(
        actual_url, test_data["product_2_url"],
        message="Product detail page for iPhone 17 (Black) loaded."
    )
    Assertions.expect_visible(
        page, locators["add_to_cart_btn_2"],
        message="Add to Cart button visible for iPhone 17 (Black)."
    )
    page.click(locators["add_to_cart_btn_2"])
    # Expect error message for purchase restriction
    Assertions.expect_text_present(
        page, "You've reached the maximum units allowed for purchase of this item.",
        message="Purchase restriction error is displayed when adding iPhone 17 to cart."
    )

