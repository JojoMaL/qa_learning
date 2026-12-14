import re

import pytest
from playwright.sync_api import expect

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

BACKPACK = "Sauce Labs Backpack"


@pytest.mark.smoke
@pytest.mark.ui
def test_login_success(page):
    login_page = LoginPage(page)
    login_page.open()
    expect(page).to_have_title("Swag Labs")

    login_page.login("standard_user", "secret_sauce")

    expect(page).to_have_url(re.compile(r"/inventory\.html$"))
    expect(InventoryPage(page).title).to_have_text("Products")


@pytest.mark.smoke
@pytest.mark.ui
@pytest.mark.parametrize("username, password, expected_message", [
    ("locked_out_user", "secret_sauce",
     "Epic sadface: Sorry, this user has been locked out."),
    ("invalid_user", "password",
     "Epic sadface: Username and password do not match any user in this service"),
    ("standard_user", "wrong_password",
     "Epic sadface: Username and password do not match any user in this service"),
    ("", "", "Epic sadface: Username is required"),
    ("standard_user", "", "Epic sadface: Password is required"),
], ids=["locked_out", "unknown_user", "wrong_password", "empty_fields", "empty_password"])
def test_login_error(page, username, password, expected_message):
    login_page = LoginPage(page)
    login_page.open()

    login_page.login(username, password)

    expect(login_page.error_message).to_have_text(expected_message)
    expect(page).not_to_have_url(re.compile(r"/inventory\.html$"))


@pytest.mark.ui
@pytest.mark.parametrize("checkout_data", [
    {"first_name": "Jose", "last_name": "Mantecon", "zip_code": "97000"},
    {"first_name": "Carlos", "last_name": "Test", "zip_code": "97100"},
], ids=["jose", "carlos"])
def test_complete_purchase(logged_page, checkout_data):
    inventory_page = InventoryPage(logged_page)
    cart_page = CartPage(logged_page)
    checkout_page = CheckoutPage(logged_page)

    expect(inventory_page.title).to_have_text("Products")
    price = inventory_page.product_price(BACKPACK)

    inventory_page.add_product_to_cart(BACKPACK)
    expect(inventory_page.cart_badge).to_have_text("1")

    cart_page.open_cart()
    expect(cart_page.items).to_have_count(1)
    expect(cart_page.items.first).to_contain_text(BACKPACK)
    expect(cart_page.items.first).to_contain_text(price)

    cart_page.proceed_to_checkout()
    expect(checkout_page.title).to_have_text("Checkout: Your Information")

    checkout_page.fill_checkout_data(**checkout_data)
    checkout_page.continue_to_overview()

    # With one item in the cart, the item total must equal that item's price
    expect(checkout_page.title).to_have_text("Checkout: Overview")
    expect(checkout_page.item_total).to_have_text(f"Item total: {price}")
    expect(checkout_page.tax).to_have_text("Tax: $2.40")
    expect(checkout_page.total).to_have_text("Total: $32.39")

    checkout_page.finish_purchase()

    expect(checkout_page.complete_header).to_have_text("Thank you for your order!")
    expect(inventory_page.cart_badge).to_have_count(0)


@pytest.mark.ui
def test_checkout_requires_first_name(logged_page):
    inventory_page = InventoryPage(logged_page)
    cart_page = CartPage(logged_page)
    checkout_page = CheckoutPage(logged_page)

    inventory_page.add_product_to_cart(BACKPACK)
    cart_page.open_cart()
    cart_page.proceed_to_checkout()

    checkout_page.fill_checkout_data("", "Mantecon", "97000")
    checkout_page.continue_to_overview()

    expect(logged_page.locator("[data-test='error']")).to_have_text(
        "Error: First Name is required"
    )
    expect(checkout_page.title).to_have_text("Checkout: Your Information")
