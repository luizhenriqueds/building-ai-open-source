import requests

from pipeline.common.config import IMAGE_BASE_URL, REQUEST_TIMEOUT_SECONDS
from pipeline.stages.crawl.config import IMAGES_DIR


def read_image(file_name: str) -> bytes:
    """Read a property photo from IMAGE_BASE_URL when set, else from the local images folder.

    Args:
        file_name: Photo file name, as stored on the property.
    """
    if not IMAGE_BASE_URL:
        return (IMAGES_DIR / file_name).read_bytes()
    url = f"{IMAGE_BASE_URL.rstrip('/')}/{file_name}"
    response = requests.get(url, timeout=REQUEST_TIMEOUT_SECONDS)
    response.raise_for_status()
    return response.content
