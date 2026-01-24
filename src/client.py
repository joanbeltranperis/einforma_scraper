import random
import time
from typing import Any, Dict, Optional

import requests
from playwright.sync_api import sync_playwright
from pydantic import ValidationError

import config
import logger
from exceptions import CompanyNotFoundError, SessionExpiredError
from models import SearchResponse


class EinformaClient:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(
            {
                "accept": "application/json, text/plain, */*",
                "accept-language": "en-US,en;q=0.9,es;q=0.8",
                "user-agent": config.USER_AGENT,
                "referer": f"{config.BASE_URL}/buscar-empresas",
            }
        )
        self.refresh_session_cookies()

    def _get_browser_cookies(self) -> str:
        """Fetch fresh session cookies using Playwright."""
        logger.log_info("Refreshing session cookies...")

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(user_agent=config.USER_AGENT)
            page = context.new_page()

            page.goto(config.BASE_URL, wait_until="networkidle")
            time.sleep(random.uniform(1, 2))

            cookies = context.cookies()
            browser.close()

        logger.log_success("Session cookies refreshed successfully.")
        return "; ".join([f"{c['name']}={c['value']}" for c in cookies])

    def refresh_session_cookies(self) -> None:
        """Apply new cookies to the active session."""
        cookie_string = self._get_browser_cookies()
        self.session.headers.update({"cookie": cookie_string})

    def _request(self, method: str, url: str, **kwargs) -> Dict[str, Any]:
        """Uniform wrapper for HTTP requests and 403 handling."""
        response = self.session.request(method, url, **kwargs)

        if response.status_code == 403:
            raise SessionExpiredError("Session expired (403).")

        response.raise_for_status()
        return response.json()

    def _get_company_id(self, vat_number: str) -> str:
        """Search for a CIF and return the associated company ID."""
        params = {
            "payload": config.PAYLOAD_PARAM,
            "data": "{}",
            "q": vat_number,
            "start": "0",
            "rows": "10",
            "isFirstSearch": "true",
            "_": int(time.time() * 1000),
        }

        payload = self._request("GET", f"{config.API_BASE}/search", params=params)

        try:
            result = SearchResponse.model_validate(payload)

            company_id = result.first_company_id

            if not company_id:
                raise CompanyNotFoundError(f"No company found for CIF: {vat_number}")

            return company_id

        except ValidationError as e:
            raise CompanyNotFoundError(f"API response format changed: {e}")

    def fetch_company_by_cif(self, cif: str) -> Optional[Dict[str, Any]]:
        """Main orchestrator: Search for ID, then pull full company details."""
        try:
            company_id = self._get_company_id(cif)
            time.sleep(random.uniform(0.1, 0.4))

            self.session.headers["referer"] = (
                f"{config.BASE_URL}/rapp/ficha/empresas?id={company_id}"
            )
            params = {
                "payload": config.PAYLOAD_PARAM,
                "data": "{}",
                "_": int(time.time() * 1000),
            }
            return self._request(
                "GET", f"{config.API_BASE}/empresas/{company_id}", params=params
            )

        except CompanyNotFoundError as e:
            logger.log_warning(f"Failed to resolve CIF '{cif}': {e}")
            logger.log_info("Make sure that the CIF is correct and exists.")
            logger.log_failure_to_file(cif, str(e))
            return None
