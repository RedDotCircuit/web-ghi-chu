from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

danh_sach_viec = []
so_thu_tu_tiep_theo = 1


class ViecMoi(BaseModel):
    tieu_de: str


def tim_viec(id_viec: int):
    for viec in danh_sach_viec:
        if viec["id"] == id_viec:
            return viec
    raise HTTPException(status_code=404, detail="Khong tim thay viec")


@app.get("/")
def trang_chu():
    return {"thong_diep": "Web ghi chu dang chay"}


@app.get("/todos")
def xem_danh_sach():
    return danh_sach_viec

@app.get("/todos/{id_viec}")
def get_viec(id_viec:int):
    viec = tim_viec(id_viec)
    return {"viec": viec}

@app.post("/todos")
def them_viec(viec: ViecMoi):
    global so_thu_tu_tiep_theo
    viec_moi = {
        "id": so_thu_tu_tiep_theo,
        "tieu_de": viec.tieu_de,
        "da_xong": False,
    }
    danh_sach_viec.append(viec_moi)
    so_thu_tu_tiep_theo += 1
    return viec_moi


@app.patch("/todos/{id_viec}")
def danh_dau_xong(id_viec: int):
    viec = tim_viec(id_viec)
    viec["da_xong"] = True
    return viec


@app.delete("/todos/{id_viec}")
def xoa_viec(id_viec: int):
    viec = tim_viec(id_viec)
    danh_sach_viec.remove(viec)
    return {"thong_diep": "Da xoa", "id": id_viec}