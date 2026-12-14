[![QA tests](https://github.com/JojoMaL/qa_learning/actions/workflows/main.yml/badge.svg)](https://github.com/JojoMaL/qa_learning/actions/workflows/main.yml)

# QA Learning

UI and API test automation in Python. The UI tests drive a demo shop ([Sauce Demo](https://www.saucedemo.com)) with **Playwright**; the API tests call two public practice APIs with **requests**. Everything runs with **pytest**, locally and in GitHub Actions on every push.

## What is tested

**UI (Playwright), `tests/test_playwright.py`**

| Test | What it checks |
|---|---|
| `test_login_success` | A valid user lands on the Products page |
| `test_login_error` (5 cases) | Locked-out user, unknown user, wrong password, empty fields and empty password each show the right error and stay on the login page |
| `test_complete_purchase` (2 data sets) | Add an item, cart badge shows 1, cart holds that item at the listed price, item total / tax / total on the overview are correct, order completes and the cart empties |
| `test_checkout_requires_first_name` | Checkout without a first name is blocked with an error |

**API (requests), `tests/test_api.py`**

| API | What it checks |
|---|---|
| [JSONPlaceholder](https://jsonplaceholder.typicode.com) `/users` | GET one and all users against a JSON schema, 404 for a missing user, POST, PATCH changes only the field sent, PUT replaces the whole user, DELETE |
| [DummyJSON](https://dummyjson.com) `/auth` | 401 without a token, 400 with a wrong password, login returns a token that `/auth/me` accepts for the same user |

JSONPlaceholder is a fake API: it accepts any data and saves nothing. The tests check what it actually returns, and a comment marks where a real API should behave differently.

## How it is built

- **Page Object Model**: each page in `pages/` holds its locators and actions, so tests read as user steps.
- **Locators** by role, placeholder or `data-test` attribute, which survive styling changes.
- **Web-first assertions** (`expect(...)`): Playwright retries them until they pass or time out, so there are no fixed sleeps.
- **Fixtures** in `conftest.py`: `logged_page` starts a test already logged in; `user_payload` is the data for PUT.
- **Markers** to run a subset: `smoke`, `ui`, `api`.
- **Failure evidence**: a failing UI test saves a screenshot and a Playwright trace in `test-results/`. In CI they are uploaded as an artifact.

## Project structure

```
qa_learning/
├── pages/          # Page objects
├── tests/          # Test cases
├── conftest.py     # Shared fixtures
├── pytest.ini      # base_url, markers, browser and failure-evidence options
└── .github/workflows/main.yml   # CI
```

## Running the tests

```bash
git clone https://github.com/JojoMaL/qa_learning.git
cd qa_learning
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium

pytest                 # everything
pytest -m smoke        # critical, fast tests
pytest -m api          # API tests only
pytest -m ui           # browser tests only
pytest --headed        # watch the browser
```

To open the trace of a failed test:

```bash
playwright show-trace test-results/<test-folder>/trace.zip
```

## Author

**Jose Mantecon** · [GitHub](https://github.com/JojoMaL)
