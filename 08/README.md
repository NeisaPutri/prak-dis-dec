# Praktikum Pertemuan 08

## Nama : NEISA PUTRI SYIFAUL QOLBY

## Nim : 255410020

## Kelas : Informatika-1

---

# Laporan Praktikum Modul 8
## Arsitektur Microservices untuk Sistem Terdistribusi

---

## 1. Tujuan Praktikum
1. Memahami konsep arsitektur *microservices* serta pemisahan peran antara sisi *frontend* dan *backend* pada sistem terdistribusi.
2. Mampu menyiapkan lingkungan pengembangan Python modern menggunakan `uv` (*virtual environment*), **FastAPI**, **SQLModel**, dan **SQLite**.
3. Mampu merancang skema basis data relasional menggunakan SQLite dan menghubungkannya ke layanan Python melalui pendekatan *Object-Relational Mapping* (ORM) SQLModel.
4. Mampu membangun dan menjalankan layanan **RESTful API** sederhana menggunakan FastAPI dan server ASGI **Uvicorn**.
5. Mampu melakukan pengujian *endpoint* REST API baik melalui peramban web (*browser*) maupun alat baris perintah (*headless tool*) seperti `curl`.

---

## 2. Dasar Teori

### 2.1 Arsitektur Microservices
**Microservices** merupakan gaya arsitektur pengembangan perangkat lunak yang memecah sebuah aplikasi besar menjadi kumpulan layanan (*services*) kecil yang independen, terfokus pada satu domain bisnis tertentu, dan saling berkomunikasi melalui jaringan. Dalam sistem terdistribusi, arsitektur ini memisahkan lapisan antarmuka pengguna (*frontend* yang menangani UI/UX) dengan lapisan logika bisnis serta penyimpanan data (*backend*). Komunikasi antar layanan umumnya dilakukan menggunakan protokol standar yang ringan seperti **REST API** (berbasis HTTP/JSON), **GraphQL**, maupun **gRPC**.

### 2.2 FastAPI dan Uvicorn
**FastAPI** adalah kerangka kerja (*framework*) web modern berbasis Python untuk membangun API dengan performa tinggi berdasarkan standar OpenAPI dan *type hints* Python. Karena FastAPI berjalan secara asinkron (*asynchronous*), dibutuhkan server berbasis **ASGI** (*Asynchronous Server Gateway Interface*) seperti **Uvicorn** untuk melayani permintaan HTTP dari klien secara cepat dan konkurensi tinggi.

### 2.3 SQLModel dan SQLite
**SQLModel** adalah pustaka ORM (*Object-Relational Mapping*) untuk Python yang menggabungkan kemudahan validasi data dari **Pydantic** dengan kekuatan pengelolaan basis data relasional dari **SQLAlchemy**. Dengan SQLModel, struktur tabel basis data cukup didefinisikan satu kali sebagai kelas Python, yang sekaligus berfungsi sebagai skema validasi respons JSON pada FastAPI. **SQLite** digunakan sebagai mesin basis data relasional ringan tanpa server terpisah (*serverless*) yang menyimpan seluruh data dalam satu berkas lokal (`.db`).

---

## 3. Langkah Praktikum

### Bagian 0 & 1: Pengantar dan Prasyarat
Pada tahap awal dilakukan persiapan lingkungan kerja di dalam direktori proyek `08/src` menggunakan manajer paket `uv` dan Python versi 3.14.

1. **Instalasi dan Aktivasi Virtual Environment dengan `uv`:**
   Memeriksa versi Python yang tersedia, membuat *virtual environment* `.venv`, dan mengaktifkannya.
   ```powershell
   uv python list
   uv venv
   .venv\Scripts\Activate.ps1
   ```
   *Penjelasan:* Penggunaan *virtual environment* bertujuan mengisolasi seluruh pustaka Python proyek agar tidak berbenturan dengan pustaka global pada sistem operasi.

   ![Setup Virtual Environment](Images/01a-setup-env-install.png)

2. **Instalasi Paket FastAPI dan SQLModel:**
   Menginstal kerangka kerja FastAPI beserta dependensi standar (termasuk Uvicorn) serta pustaka ORM SQLModel ke dalam `.venv`.
   ```powershell
   uv pip install "fastapi[standard]" sqlmodel
   ```
   *Penjelasan:* Paket `fastapi[standard]` menyertakan server ASGI `uvicorn` yang diperlukan untuk menjalankan aplikasi web, sedangkan `sqlmodel` menyediakan fungsi koneksi dan pemetaan objek ke basis data.

   ![Instalasi FastAPI dan SQLModel](Images/01b-setup-env-install.png)

3. **Pembuatan Database SQLite (`departemen-sdm.db`):**
   Memastikan perangkat lunak `sqlite3` terpasang pada sistem, kemudian membuat berkas basis data `departemen-sdm.db`, membuat tabel `sdm`, menambahkan 3 baris data contoh, dan memverifikasi isinya.
   ```sql
   sqlite3 departemen-sdm.db
   CREATE TABLE sdm (id INTEGER PRIMARY KEY, npp CHAR(6), nama VARCHAR(50));
   INSERT INTO sdm (npp, nama) VALUES ('112233', 'Karyawan 1');
   INSERT INTO sdm (npp, nama) VALUES ('223344', 'Karyawan 2');
   INSERT INTO sdm (npp, nama) VALUES ('334455', 'Karyawan 3');
   SELECT * FROM sdm;
   ```
   *Penjelasan:* Perintah `CREATE TABLE` membentuk skema tabel `sdm` dengan `id` sebagai *primary key* yang terisi otomatis (*auto-increment*), `npp` bertipe karakter tetap 6 digit, dan `nama` bertipe teks variabel hingga 50 karakter.

   ![Database SQLite SDM](Images/02-sqlite-database.png)

---

### Bagian 2: Source Code (`src/service.py`)
Membuat berkas `service.py` di dalam folder `08/src/` yang mendefinisikan model ORM `Sdm`, koneksi ke `departemen-sdm.db`, manajemen sesi basis data, serta *endpoint* HTTP `GET /sdm/`.

```python
from typing import List, Optional
from fastapi import Depends, FastAPI, HTTPException
from sqlmodel import Field, Session, SQLModel, create_engine, select


class Sdm(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    npp: str
    nama: str


engine = create_engine("sqlite:///departemen-sdm.db")


def get_session():
    with Session(engine) as session:
        yield session


app = FastAPI()


@app.get("/sdm/", response_model=List[Sdm])
def read_sdm(session: Session = Depends(get_session)):
    # SQLModel select statement
    statement = select(Sdm)
    results = session.exec(statement).all()
    return results
```

*Penjelasan Kode:*
* Kelas `Sdm(SQLModel, table=True)` memetakan tabel `sdm` di SQLite menjadi objek Python.
* `create_engine("sqlite:///departemen-sdm.db")` membuat mesin koneksi ke berkas database SQLite lokal.
* Fungsi generator `get_session()` bertindak sebagai *dependency injection* (`Depends(get_session)`) untuk membuka dan menutup sesi transaksi database secara aman setiap kali ada permintaan masuk.
* Dekorator `@app.get("/sdm/", response_model=List[Sdm])` mendaftarkan rute HTTP GET pada alamat `/sdm/` yang mengeksekusi kueri `select(Sdm)` dan mengembalikan seluruh rekaman dalam format JSON.

---

### Bagian 3: Menjalankan Source Code dan Pengujian Endpoint
Menjalankan layanan `service.py` menggunakan server Uvicorn pada alamat lokal `http://127.0.0.1:8000`:

```powershell
uvicorn service:app --reload
```
*(Catatan lingkungan Windows: Apabila kebijakan Windows Application Control memblokir ekstensi C SQLAlchemy atau wrapper `.exe`, digunakan variabel `$env:DISABLE_SQLALCHEMY_CEXT="1"` serta pemanggilan modul melalui `.venv\Scripts\python.exe -m uvicorn service:app --reload`).*

![Server Uvicorn SDM](Images/03a-uvicorn-server.png)

Setelah server aktif (`Application startup complete`), layanan diuji melalui dua cara:

1. **Pengujian melalui Browser (`http://localhost:8000/sdm/`):**
   Peramban mengirimkan permintaan HTTP GET ke *endpoint* `/sdm/` dan menerima balasan berupa array objek JSON berisi 3 data karyawan.

   ![Browser Endpoint SDM](Images/03b-browser-endpoint.png)

2. **Pengujian melalui Headless Tool (`curl`):**
   Menggunakan utilitas baris perintah `curl` untuk memverifikasi respons mentah JSON dari server tanpa antarmuka grafis.
   ```powershell
   curl.exe http://localhost:8000/sdm/
   ```

   ![Curl Endpoint SDM](Images/03c-curl-endpoint.png)

---

## 4. Tugas

Sesuai instruksi tugas pada Modul 8, dibuat studi kasus layanan **Inventaris Produk** menggunakan database baru bernama `inventaris.db` dan tabel `produk`.

### 4.1 Membuat Tabel Baru Menggunakan SQLite
Membuat basis data `inventaris.db` beserta tabel `produk` yang memiliki 1 *primary key* (`id`) serta mencakup kelima tipe data yang disyaratkan (`INT`, `CHAR`, `VARCHAR`, `BOOLEAN`, dan `FLOAT`):

```sql
sqlite3 inventaris.db

CREATE TABLE produk (
    id INTEGER PRIMARY KEY,
    kode_produk CHAR(6),
    nama_produk VARCHAR(50),
    stok INT,
    harga FLOAT,
    tersedia BOOLEAN
);

.schema produk
.quit
```

*Penjelasan:*
* `id INTEGER PRIMARY KEY` berfungsi sebagai identitas unik setiap baris produk.
* `kode_produk CHAR(6)` menyimpan kode unik produk sepanjang 6 karakter tetap.
* `nama_produk VARCHAR(50)` menyimpan nama produk dengan panjang teks dinamis maksimal 50 karakter.
* `stok INT` menyimpan jumlah ketersediaan stok dalam bilangan bulat.
* `harga FLOAT` menyimpan nominal harga produk dalam bilangan pecahan/desimal.
* `tersedia BOOLEAN` menyimpan status ketersediaan barang (`True`/`1` untuk tersedia, `False`/`0` untuk habis).

![Membuat Tabel Produk](Images/04a-tugas-sqlite-tabel.png)

---

### 4.2 Mengisi 5 Data Menggunakan Script Python (`src/seed_produk.py`)
Membuat skrip Python `seed_produk.py` di dalam direktori `08/src/` untuk memasukkan 5 data produk ke dalam tabel `produk` menggunakan SQLModel `Session`:

```python
from sqlmodel import Field, Session, SQLModel, create_engine


class Produk(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    kode_produk: str
    nama_produk: str
    stok: int
    harga: float
    tersedia: bool


engine = create_engine("sqlite:///inventaris.db")


def seed_data():
    daftar_produk = [
        Produk(kode_produk="PRD001", nama_produk="Laptop Kerja", stok=12, harga=8500000.0, tersedia=True),
        Produk(kode_produk="PRD002", nama_produk="Mouse Wireless", stok=45, harga=150000.5, tersedia=True),
        Produk(kode_produk="PRD003", nama_produk="Keyboard Mekanikal", stok=20, harga=650000.0, tersedia=True),
        Produk(kode_produk="PRD004", nama_produk="Monitor 24 Inch", stok=0, harga=1850000.75, tersedia=False),
        Produk(kode_produk="PRD005", nama_produk="Headset USB", stok=15, harga=325000.0, tersedia=True),
    ]

    with Session(engine) as session:
        session.add_all(daftar_produk)
        session.commit()
        print("Berhasil memasukkan 5 data produk!")


if __name__ == "__main__":
    seed_data()
```

Skrip dijalankan dan diverifikasi isinya melalui SQLite:
```powershell
python seed_produk.py
sqlite3 inventaris.db "SELECT * FROM produk;"
```

*Penjelasan:* Metode `session.add_all(daftar_produk)` memasukkan kelima instansi objek `Produk` sekaligus ke dalam antrean transaksi, kemudian `session.commit()` menyimpannya secara permanen ke berkas `inventaris.db`. Terlihat nilai boolean `True` dan `False` otomatis dikonversi SQLite menjadi `1` dan `0`.

![Seed Data Python](Images/04b-tugas-seed-python.png)

---

### 4.3 Membuat RESTful API Endpoint (`src/tugas_service.py`)
Membuat berkas layanan baru `tugas_service.py` di dalam direktori `08/src/` untuk menyediakan *endpoint* RESTful API `GET /produk/` yang menampilkan seluruh data produk dari `inventaris.db`:

```python
from typing import List
from fastapi import Depends, FastAPI
from sqlmodel import Field, Session, SQLModel, create_engine, select


class Produk(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    kode_produk: str
    nama_produk: str
    stok: int
    harga: float
    tersedia: bool


engine = create_engine("sqlite:///inventaris.db")


def get_session():
    with Session(engine) as session:
        yield session


app = FastAPI()


@app.get("/produk/", response_model=List[Produk])
def read_produk(session: Session = Depends(get_session)):
    statement = select(Produk)
    results = session.exec(statement).all()
    return results
```

Server Uvicorn dijalankan untuk mengaktifkan layanan tugas:
```powershell
$env:DISABLE_SQLALCHEMY_CEXT="1"
.venv\Scripts\python.exe -m uvicorn tugas_service:app --reload
```

*Penjelasan:* Berkas `tugas_service.py` membungkus tabel `produk` ke dalam layanan web FastAPI. Parameter `response_model=List[Produk]` memastikan FastAPI melakukan serialisasi tipe data SQLite (seperti `1`/`0` pada kolom `tersedia`) kembali menjadi tipe JSON standar (`true`/`false`) saat dikirimkan ke klien.

![Server Uvicorn Tugas](Images/04c-tugas-uvicorn.png)

---

### 4.4 Menampilkan Hasil RESTful API Endpoint Menggunakan `curl`
Menguji *endpoint* `http://localhost:8000/produk/` melalui terminal menggunakan perintah `curl`:

```powershell
curl.exe http://localhost:8000/produk/
```

*Penjelasan:* Perintah `curl` berhasil menerima kode status HTTP `200 OK` beserta tubuh respons berupa array JSON yang memuat seluruh 5 rekaman produk (`PRD001` hingga `PRD005`) lengkap dengan nilai atribut `INT`, `CHAR`, `VARCHAR`, `FLOAT`, dan `BOOLEAN` yang akurat.

![Hasil Curl Tugas](Images/04d-tugas-curl.png)

---

## 5. Pembahasan

1. **Integrasi ORM dan Serialisasi Tipe Data:**
   Penggunaan **SQLModel** menyederhanakan pengembangan *microservice* karena satu definisi kelas model (`Sdm` maupun `Produk`) berperan ganda sebagai pemetaan tabel relasional di SQLite dan skema validasi respons JSON pada FastAPI. Pada bagian tugas, SQLite menyimpan nilai `BOOLEAN` sebagai bilangan bulat `1` dan `0`, namun saat diakses melalui *endpoint* `/produk/`, FastAPI secara otomatis mengonversinya kembali menjadi format JSON `true` dan `false` sesuai anotasi tipe `bool` pada kelas `Produk`.

2. **Isolasi Layanan pada Arsitektur Microservices:**
   Pemisahan antara `service.py` (yang mengelola domain `departemen-sdm.db`) dan `tugas_service.py` (yang mengelola domain `inventaris.db`) mencerminkan prinsip dasar *microservices*, yaitu setiap layanan memiliki basis data dan tanggung jawab domainnya masing-masing (*database-per-service*) serta mengekspos antarmuka komunikasi standar berupa REST API.

3. **Penyesuaian Lingkungan Eksekusi di Windows:**
   Pada lingkungan praktikum berbasis Windows dengan kebijakan keamanan *Application Control policy*, pemuatan berkas biner ekstensi C/Cython (`.pyd`) di dalam *virtual environment* lokal dapat terblokir. Kendala ini dapat diatasi dengan menjalankan SQLAlchemy dalam mode *pure Python* (`DISABLE_SQLALCHEMY_CEXT=1` / `--no-binary sqlalchemy`) serta mengeksekusi Uvicorn langsung melalui interpreter Python (`python -m uvicorn`), sehingga layanan tetap berjalan stabil tanpa mengubah kode sumber aplikasi.

---

## 6. Kesimpulan
Praktikum Modul 8 berhasil mengimplementasikan layanan *backend* berbasis arsitektur *microservices* menggunakan REST API dengan **FastAPI**, **SQLModel**, **Uvicorn**, dan **SQLite**. Baik pada studi kasus contoh (`departemen-sdm.db` melalui *endpoint* `/sdm/`) maupun pada bagian tugas (`inventaris.db` melalui *endpoint* `/produk/`), seluruh operasi pembuatan tabel multi-tipe data, pengisian data melalui skrip Python, hingga penyajian data dalam format JSON dapat berjalan dengan baik dan terverifikasi melalui *browser* maupun `curl`.

---














 <p align="center">

**Praktikum Pert 8 — Git dan GitHub**

*Sistem Terdistribusi dan Terdesentralisasi*

</p>