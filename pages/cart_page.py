from playwright.sync_api import Page


class CartPage:

    def __init__(self, page: Page):
        self.page = page

        self.cart_link = page.locator("[data-test='shopping-cart-link']")
        self.items = page.locator("[data-test='inventory-item']")

    def open_cart(self):
        self.cart_link.click()

    def proceed_to_checkout(self):
        self.page.get_by_role("button", name="Checkout").click()
