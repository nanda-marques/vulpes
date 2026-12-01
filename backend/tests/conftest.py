import os
import tempfile
import cv2
import pytest

# Banco temporário para os testes (definido antes de importar a aplicação).
_tmp = tempfile.mkdtemp(prefix="sentinel-tests-")
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/test.db"


def qr_png(text: str, ext: str = ".png") -> bytes:
    image = cv2.QRCodeEncoder_create().encode(text)
    image = cv2.copyMakeBorder(image, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)
    image = cv2.resize(image, None, fx=8, fy=8, interpolation=cv2.INTER_NEAREST)
    ok, encoded = cv2.imencode(ext, image)
    assert ok
    return encoded.tobytes()


@pytest.fixture
def make_qr():
    return qr_png
