import pytest
import requests

from pipeline.stages.visual import images


def test_reads_from_the_local_folder_by_default(monkeypatch, tmp_path):
    (tmp_path / "1.jpg").write_bytes(b"local")
    monkeypatch.setattr(images, "IMAGE_BASE_URL", None)
    monkeypatch.setattr(images, "IMAGES_DIR", tmp_path)
    assert images.read_image("1.jpg") == b"local"


def test_reads_over_http_when_a_base_url_is_set(monkeypatch):
    class Response:
        content = b"remote"

        def raise_for_status(self):
            pass

    requested = []
    monkeypatch.setattr(images, "IMAGE_BASE_URL", "http://host/images/")
    monkeypatch.setattr(
        images.requests, "get", lambda url, timeout: requested.append(url) or Response()
    )
    assert images.read_image("1.jpg") == b"remote"
    assert requested == ["http://host/images/1.jpg"]


def test_http_errors_are_raised(monkeypatch):
    class Response:
        def raise_for_status(self):
            raise requests.HTTPError("404")

    monkeypatch.setattr(images, "IMAGE_BASE_URL", "http://host")
    monkeypatch.setattr(images.requests, "get", lambda url, timeout: Response())
    with pytest.raises(requests.HTTPError):
        images.read_image("missing.jpg")
