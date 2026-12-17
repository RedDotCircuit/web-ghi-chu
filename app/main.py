from contextlib import asynccontextmanager

import psycopg
from fastapi import FastAPI, HTTPException
from psycopg.rows import dict_row
from pydantic import BaseModel


def ket_noi():
    # Địa chỉ, người dùng, mật khẩu được đọc từ các biến PG...
    return psycopg.connect(row_factory=dict_row)


def tao_bang():
    with ket_noi() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS viec (
                id SERIAL PRIMARY KEY,
                tieu_de TEXT NOT NULL,
                da_xong BOOLEAN NOT NULL DEFAULT FALSE
            )
        """)


@asynccontextmanager
async def lifespan(app: FastAPI):
    tao_bang()
    yield


app = FastAPI(lifespan=lifespan)


class ViecMoi(BaseModel):
    tieu_de: str


def chay_mot_dong(cau_lenh: str, tham_so: tuple):
    with ket_noi() as conn:
        viec = conn.execute(cau_lenh, tham_so).fetchone()
    if viec is None:
        raise HTTPException(status_code=404, detail="Khong tim thay viec")
    return viec


@app.get("/")
def trang_chu():
    return {"thong_diep": "Web ghi chu dang chay"}


@app.get("/todos")
def xem_danh_sach():
    with ket_noi() as conn:
        return conn.execute("SELECT * FROM viec ORDER BY id").fetchall()


@app.get("/todos/{id_viec}")
def get_viec(id_viec: int):
    return chay_mot_dong("SELECT * FROM viec WHERE id = %s", (id_viec,))


@app.post("/todos")
def them_viec(viec: ViecMoi):
    return chay_mot_dong(
        "INSERT INTO viec (tieu_de) VALUES (%s) RETURNING *", (viec.tieu_de,)
    )


@app.patch("/todos/{id_viec}")
def danh_dau_xong(id_viec: int):
    return chay_mot_dong(
        "UPDATE viec SET da_xong = TRUE WHERE id = %s RETURNING *", (id_viec,)
    )


@app.delete("/todos/{id_viec}")
def xoa_viec(id_viec: int):
    chay_mot_dong("DELETE FROM viec WHERE id = %s RETURNING *", (id_viec,))
    return {"thong_diep": "Da xoa", "id": id_viec}