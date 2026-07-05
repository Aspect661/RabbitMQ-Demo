import logging

import requests
from bs4 import BeautifulSoup
from celery import shared_task

logger = logging.getLogger(__name__)


@shared_task(name="tasks.send_email", bind=True, max_retries=3, default_retry_delay=10)
def async_send_email(self, email: str, subject: str, body: str) -> dict:
    """Simulate a costly email dispatch so callers can see async behavior."""
    from time import sleep

    logger.info("sending email to %s: %s", email, subject)
    sleep(5)
    return {"success": True, "email": email, "subject": subject, "body": body}


@shared_task(name="tasks.parse_exploits", bind=True, max_retries=3, default_retry_delay=10)
def async_parse_exploits(self) -> list:
    """Scrape the MITRE Exploit-DB reference map for CVE/exploit id pairs."""
    from flask import current_app

    url = current_app.config["EXPLOIT_DB_URL"]
    row_limit = current_app.config["EXPLOIT_DB_ROW_LIMIT"]

    try:
        response = requests.get(url, timeout=20)
        response.raise_for_status()
    except requests.RequestException as err:
        logger.warning("failed to fetch %s: %s", url, err)
        raise self.retry(exc=err)

    soup = BeautifulSoup(response.content, "html.parser")

    table = None
    for child in soup.find_all("table"):
        if len(child.find_all("tr")) > 100:
            table = child
            break

    if table is None:
        return []

    exploits = []
    for count, row in enumerate(table.find_all("tr")):
        if count > row_limit:
            break

        cells = row.find_all("td")
        if len(cells) < 2:
            continue

        exploit_id = cells[0].get_text(strip=True)
        cve_id = cells[1].get_text(strip=True)
        exploits.append([exploit_id, cve_id])

    return exploits
