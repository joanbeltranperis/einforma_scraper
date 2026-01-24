import json
import random
import time
from pathlib import Path
from typing import Any, Dict, List

import requests

import logger
from client import EinformaClient
from exceptions import SessionExpiredError


def save_data(cif: str, data: Dict[str, Any]) -> None:
    filename = Path(f"company_{cif}.json")
    with filename.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)
    logger.log_success(f"Company data saved to '{filename}'")


def process_cif(client: EinformaClient, cif: str) -> None:
    try:
        data = client.fetch_company_by_cif(cif)
        if data:
            save_data(cif, data)

    except SessionExpiredError:
        logger.log_warning("HTTP 403 detected. Refreshing session and retrying...")
        try:
            client.refresh_session_cookies()
            data = client.fetch_company_by_cif(cif)
            if data:
                save_data(cif, data)
        except Exception as e:
            logger.log_error(f"Retry failed for CIF '{cif}': {e}")
            logger.log_failure_to_file(cif, f"Failed after refresh: {e}")

    except requests.HTTPError as e:
        status = e.response.status_code if e.response else "Unknown"
        logger.log_error(f"HTTP error processing '{cif}': {status}")
        logger.log_failure_to_file(cif, f"HTTP error {status}")

    except Exception as e:
        logger.log_error(f"Unexpected error processing '{cif}': {e}")
        logger.log_failure_to_file(cif, f"Unexpected error: {e}")


def main(cif_list: List[str]) -> None:
    logger.log_info("Starting EINFORMA company data extraction process")
    logger.log_muted(f"Total CIFs to process: {len(cif_list)}")

    client = EinformaClient()

    for index, cif in enumerate(cif_list, start=1):
        print()
        logger.log_info(
            f"[{index}/{len(cif_list)}] Processing CIF: {logger.Colors.BOLD}{cif}{logger.Colors.RESET}"
        )

        process_cif(client, cif)

        if index < len(cif_list):
            wait_time = abs(random.gauss(8, 2))
            logger.log_muted(f"Waiting {wait_time:.2f}s before next request...")
            time.sleep(wait_time)

    logger.log_info("Process finished successfully.")


if __name__ == "__main__":
    CIFS = ["A28369395"]
    main(CIFS)
