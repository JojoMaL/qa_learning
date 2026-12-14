from playwright.sync_api import Page


class InventoryPage:

    def __init__(self, page: Page):
        self.page = page

        self.title = page.locator("[data-test='title']")
        self.products = page.locator(".inventory_item")
        self.cart_badge = page.locator("[data-test='shopping-cart-badge']")

    def product(self, product_name: str):
        return self.products.filter(has_text=product_name)

    def product_price(self, product_name: str) -> str:
        return self.product(product_name).locator(
            "[data-test='inventory-item-price']"
        ).inner_text()

    def add_product_to_cart(self, product_name: str):
        self.product(product_name).get_by_role(
            "button", name="Add to cart"
        ).click()
