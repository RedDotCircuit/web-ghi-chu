import pytest
from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)


@pytest.fixture(autouse=True)
def lam_sach():
    main.tao_bang()
    with main.ket_noi() as conn:
        conn.execute("TRUNCATE viec RESTART IDENTITY")


def test_trang_chu():
    phan_hoi = client.get("/")
    assert phan_hoi.status_code == 200
    assert phan_hoi.json() == {"thong_diep": "Web ghi chu dang chay"}


def test_danh_sach_ban_dau_rong():
    phan_hoi = client.get("/todos")
    assert phan_hoi.status_code == 200
    assert phan_hoi.json() == []


def test_them_viec():
    phan_hoi = client.post("/todos", json={"tieu_de": "Hoc pytest"})
    assert phan_hoi.status_code == 200
    assert phan_hoi.json() == {"id": 1, "tieu_de": "Hoc pytest", "da_xong": False}
    assert len(client.get("/todos").json()) == 1


def test_danh_dau_xong():
    client.post("/todos", json={"tieu_de": "Hoc pytest"})
    phan_hoi = client.patch("/todos/1")
    assert phan_hoi.status_code == 200
    assert phan_hoi.json()["da_xong"] is True


def test_xoa_viec():
    client.post("/todos", json={"tieu_de": "Hoc pytest"})
    phan_hoi = client.delete("/todos/1")
    assert phan_hoi.status_code == 200
    assert client.get("/todos").json() == []


def test_viec_khong_ton_tai_tra_404():
    phan_hoi = client.patch("/todos/99")
    assert phan_hoi.status_code == 404


def test_get_viec_timthay():
    client.post("/todos", json={"tieu_de": "Hoc pytest"})
    phan_hoi = client.get("/todos/1")
    assert phan_hoi.status_code == 200
    assert phan_hoi.json() == {"id": 1, "tieu_de": "Hoc pytest", "da_xong": False}


def test_get_viec_khongtimthay():
    client.post("/todos", json={"tieu_de": "Hoc pytest"})
    phan_hoi = client.get("/todos/99")
    assert phan_hoi.status_code == 404