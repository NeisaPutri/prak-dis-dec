# Praktikum Pertemuan 08

## Nama : NEISA PUTRI SYIFAUL QOLBY

## Nim : 255410020

## Kelas : Informatika-1

---


# Modul 9 - Arsitektur Microservices untuk Sistem Terdistribusi: GraphQL dan gRPC

## 0. Pengantar & Persiapan Lingkungan (*Environment*)

Dalam pengembangan sistem terdistribusi modern, arsitektur **Microservices** memecah sebuah aplikasi besar menjadi kumpulan layanan kecil yang independen, terisolasi, dan saling berkomunikasi melalui jaringan. Bagian antarmuka pengguna (*frontend*) bertindak sebagai titik interaksi utama yang mengirimkan permintaan data maupun eksekusi fungsi ke berbagai layanan di sisi *backend*.

Pada praktikum ini diimplementasikan dua paradigma komunikasi antar layanan (*inter-service communication*) yang sangat populer selain REST API, yaitu:
1. **GraphQL:** Bahasa query dan *runtime* untuk API yang memungkinkan *client* menentukan struktur serta atribut data yang dibutuhkan secara presisi dalam satu kali permintaan.
2. **gRPC (*gRPC Remote Procedure Calls*):** Kerangka kerja RPC performa tinggi yang memanfaatkan HTTP/2 dan **Protocol Buffers** sebagai bahasa definisi antarmuka (*Interface Definition Language* / IDL) sekaligus mekanisme serialisasi data biner yang ringkas.

Kedua layanan backend tersebut dihubungkan ke basis data relasional **SQLite** menggunakan pustaka **SQLModel** sebagai lapisan ORM (*Object-Relational Mapping*).

---

### Prasyarat & Konfigurasi Virtual Environment (`uv`)

Untuk menjaga isolasi dependensi antar layanan *server* dan *client*, setiap direktori kerja dikonfigurasi menggunakan manajer paket **`uv`** dengan tahapan sebagai berikut:

1. **Basis Data Sumber:**
   * Menggunakan basis data `departemen-sdm.db` dari Pertemuan 8 untuk seluruh pengujian materi dasar (GraphQL dan gRPC).
   * Menggunakan basis data `inventaris.db` (hasil tugas Pertemuan 8) untuk penyelesaian bagian **Tugas**.
2. **Manajemen Versi Python:**
   * Mengunci versi interpreter Python ke `Python 3.14.5` menggunakan `uv python pin` sehingga konsisten di seluruh lingkungan kerja.
3. **Pembuatan & Isolasi Virtual Environment (`.venv`):**
   * Membuat lingkungan virtual secara terpisah pada empat direktori utama praktikum (`src/graphql/server`, `src/graphql/client`, `src/grpc/server`, dan `src/grpc/client`) menggunakan perintah `uv venv`.
   * Mengaktifkan masing-masing `.venv` sebelum melakukan instalasi paket dengan `uv pip install -r requirements.txt` agar pustaka sisi *server* (seperti `strawberry-graphql`, `sqlmodel`, `grpcio-tools`) tidak bercampur dengan pustaka sisi *client* (seperti `gql`, `aiohttp`).
4. **Penyesuaian Lingkungan Sistem Operasi (Windows):**
   * Menetapkan variabel lingkungan `$env:DISABLE_SQLALCHEMY_CEXT=1` sebelum menjalankan server yang menggunakan SQLAlchemy/SQLModel untuk menghindari pemblokiran ekstensi C oleh kebijakan keamanan Windows (*Application Control Policy*).
   * Menggunakan pengikatan alamat IPv4 eksplisit `127.0.0.1` pada gRPC server untuk mencegah konflik *port binding* IPv6 (`[::]:50051`).

---

### Struktur Direktori Praktikum & Tugas

Seluruh kode sumber, skema kontrak layanan, basis data, serta bukti tangkapan layar disusun secara terstruktur di dalam direktori `09/` sebagai berikut:

```text
09/
├── Images/
│   ├── 01-graphql-server.png
│   ├── 02-graphiql-explorer.png
│   ├── 03-graphql-client.png
│   ├── 04a-grpc-proto-compile.png
│   ├── 04b-grpc-server.png
│   ├── 04c-grpc-client.png
│   ├── 05-tugas-graphql-client.png
│   ├── 06a-tugas-grpc-compile.png
│   └── 06b-tugas-grpc-client.png
├── src/
│   ├── graphql/
│   │   ├── client/
│   │   │   ├── graphql-client.py
│   │   │   └── requirements.txt
│   │   └── server/
│   │       ├── departemen-sdm.db
│   │       ├── graphql-server.py
│   │       └── requirements.txt
│   ├── grpc/
│   │   ├── client/
│   │   │   ├── client.py
│   │   │   ├── service.proto
│   │   │   ├── service_pb2.py
│   │   │   ├── service_pb2_grpc.py
│   │   │   └── requirements.txt
│   │   └── server/
│   │       ├── departemen-sdm.db
│   │       ├── server.py
│   │       ├── service.proto
│   │       ├── service_pb2.py
│   │       ├── service_pb2_grpc.py
│   │       └── requirements.txt
│   └── tugas/
│       ├── graphql/
│       │   ├── client/
│       │   │   └── graphql-client.py
│       │   └── server/
│       │       ├── inventaris.db
│       │       └── graphql-server.py
│       └── grpc/
│           ├── client/
│           │   ├── client.py
│           │   ├── service.proto
│           │   ├── service_pb2.py
│           │   └── service_pb2_grpc.py
│           └── server/
│               ├── inventaris.db
│               ├── server.py
│               ├── service.proto
│               ├── service_pb2.py
│               └── service_pb2_grpc.py
└── README.md
```

---

## 1. Implementasi GraphQL (`departemen-sdm.db`)

Berbeda dengan arsitektur REST API yang menyediakan banyak *endpoint* dengan struktur respons tetap (sering menimbulkan masalah *over-fetching* maupun *under-fetching*), **GraphQL** hanya mengekspos satu *endpoint* tunggal (`/graphql`). *Client* mengirimkan dokumen query yang mendefinisikan secara persis *field* apa saja yang ingin diambil dari skema yang telah didefinisikan di sisi *server*.

### 1.1. GraphQL Server & GraphiQL Explorer

Pada sisi *server* (`src/graphql/server/graphql-server.py`), digunakan pustaka **Strawberry** (`strawberry-graphql`) yang terintegrasi dengan **SQLModel**.
* Dekorator `@strawberry.type` dipasangkan pada kelas model `Sdm` (`id`, `npp`, `nama`) sehingga kelas tersebut sekaligus berfungsi sebagai representasi tabel SQLite (`table=True`) dan tipe objek pada skema GraphQL.
* Fungsi *resolver* `get_sdms()` membuka sesi koneksi ke `departemen-sdm.db`, mengeksekusi perintah `select(Sdm)`, dan mengembalikan seluruh rekaman data karyawan.
* Kelas root `Query` mengekspos *field* `sdms` yang terhubung ke *resolver* tersebut, lalu dikompilasi menjadi objek `strawberry.Schema`.

![GraphQL Server](Images/01-graphql-server.png)
* **Analisis & Penjelasan Gambar (`01-graphql-server.png`):**
  Tangkapan layar di atas memperlihatkan aktivitas terminal pada direktori `09/src/graphql/server` dengan lingkungan virtual `(server)` yang telah aktif. Setelah mengatur variabel lingkungan `$env:DISABLE_SQLALCHEMY_CEXT=1`, perintah `strawberry dev graphql-server` dijalankan untuk memuat modul `graphql-server.py` dalam mode pengembangan (*development server* berbasis ASGI/Uvicorn). Pesan keluaran `Running strawberry on http://0.0.0.0:8000/graphql` menandakan bahwa *endpoint* GraphQL telah aktif, siap menerima permintaan HTTP POST berisi query, serta menyediakan antarmuka web **GraphiQL** pada port `8000`.

Untuk menguji validitas skema dan *resolver* secara visual sebelum membuat kode *client*, dilakukan pengujian langsung melalui peramban web (*browser*) pada alamat `http://localhost:8000/graphql`.

![GraphiQL Explorer](Images/02-graphiql-explorer.png)
* **Analisis & Penjelasan Gambar (`02-graphiql-explorer.png`):**
  Tangkapan layar ini menampilkan antarmuka **GraphiQL Explorer** yang dibagi menjadi dua panel utama:
  1. **Panel Kiri (Editor Query):** Berisi dokumen query `{ sdms { id npp nama } }` yang meminta daftar seluruh SDM beserta ketiga atributnya. GraphiQL secara otomatis melakukan introspeksi skema sehingga menyediakan fitur pelengkapan otomatis (*auto-complete*) dan validasi sintaks.
  2. **Panel Kanan (Hasil Respons JSON):** Setelah tombol eksekusi (*Execute query* / `Ctrl+Enter`) ditekan, *server* memproses query melalui fungsi `get_sdms()` dan mengembalikan objek JSON di bawah kunci `"data" -> "sdms"` yang berisi 3 rekaman lengkap (`Karyawan 1` dengan NPP `112233`, `Karyawan 2` dengan NPP `223344`, dan `Karyawan 3` dengan NPP `334455`).

### 1.2. GraphQL Client

Pada skenario aplikasi terdistribusi yang sesungguhnya, konsumsi layanan GraphQL dilakukan secara terprogram oleh layanan lain atau aplikasi *client* menggunakan kode program. Pada direktori `src/graphql/client/graphql-client.py`, digunakan pustaka **`gql`** dengan mekanisme transport asinkron **`AIOHTTPTransport`**.

![GraphQL Client](Images/03-graphql-client.png)
* **Analisis & Penjelasan Gambar (`03-graphql-client.png`):**
  Tangkapan layar di atas menunjukkan terminal pada direktori `09/src/graphql/client` dengan lingkungan virtual `(client)` yang aktif saat mengeksekusi perintah `python graphql-client.py`. Skrip tersebut membuka sesi koneksi asinkron (`async with client as session`) menuju `http://localhost:8000/graphql`, mengirimkan operasi `query getSdms`, dan menerima respons terstruktur. Output yang tercetak di terminal berupa objek *dictionary* Python `{'sdms': [{'id': 1, 'npp': '112233', 'nama': 'Karyawan 1'}, ...]}` membuktikan bahwa komunikasi *client-server* berbasis GraphQL berjalan sukses tanpa kesalahan.

---

## 2. Implementasi gRPC (`departemen-sdm.db`)

**gRPC** menawarkan komunikasi antar layanan berlatensi rendah dan efisiensi *bandwidth* tinggi karena menggunakan protokol transport **HTTP/2** serta format pertukaran data biner **Protocol Buffers** (*protobuf*), bukan teks JSON seperti pada REST maupun GraphQL.

### Kompilasi Protocol Buffers (`service.proto`)

Dalam alur kerja gRPC, kontrak layanan dan struktur pesan (*message*) harus didefinisikan terlebih dahulu di dalam file `.proto` menggunakan sintaks `proto3`. File `service.proto` mendefinisikan:
* `SdmRequest`: Struktur pesan permintaan yang membawa parameter `int32 id = 1`.
* `SdmResponse`: Struktur pesan balasan yang membawa atribut `id`, `npp`, dan `nama`.
* `SdmService`: Definisi layanan RPC yang menyediakan prosedur jarak jauh `rpc GetSdm (SdmRequest) returns (SdmResponse)`.

File `.proto` tidak dapat langsung dieksekusi oleh Python, sehingga wajib dikompilasi menggunakan kompiler **`protoc`** (`grpc_tools.protoc`) untuk menghasilkan kode *message serialization* dan *client/server stub*.

![gRPC Proto Compile](Images/04a-grpc-proto-compile.png)
* **Analisis & Penjelasan Gambar (`04a-grpc-proto-compile.png`):**
  Tangkapan layar ini memperlihatkan proses kompilasi file `service.proto` pada direktori `09/src/grpc/server` menggunakan perintah `python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. service.proto`. Pengecekan direktori berikutnya (`dir service_pb2*`) memverifikasi bahwa dua berkas kode Python telah berhasil dibangkitkan secara otomatis:
  1. `service_pb2.py` (berukuran `1644` bytes): Berisi kelas-kelas struktur pesan `SdmRequest` dan `SdmResponse` beserta logika serialisasi/deserialisasi biner Protocol Buffers.
  2. `service_pb2_grpc.py` (berukuran `3339` bytes): Berisi kelas dasar `SdmServiceServicer` untuk diimplementasikan di sisi *server* serta kelas `SdmServiceStub` untuk dipanggil di sisi *client*.
  *(Proses kompilasi identik juga dijalankan pada direktori `09/src/grpc/client` agar kontrak proto di kedua sisi selalu sinkron).*

### 2.1. gRPC Server

Berkas `src/grpc/server/server.py` mengimplementasikan kelas turunan `SdmServiceServicer` yang menimpa (*override*) metode `GetSdm(self, request, context)`. Ketika menerima permintaan dari *client*, *server* melakukan pencarian pada tabel `Sdm` di `departemen-sdm.db` menggunakan klausa `where(Sdm.id == request.id)`. Jika rekaman tidak ditemukan, *server* menyetel kode status standar gRPC `grpc.StatusCode.NOT_FOUND` beserta pesan detail `"User not found"` pada objek `context`.

![gRPC Server](Images/04b-grpc-server.png)
* **Analisis & Penjelasan Gambar (`04b-grpc-server.png`):**
  Tangkapan layar terminal pada direktori `09/src/grpc/server` ini menunjukkan eksekusi `python server.py`. Server gRPC diinisialisasi menggunakan `ThreadPoolExecutor(max_workers=10)` untuk menangani hingga 10 permintaan konkuren secara paralel, mendaftarkan `SdmServiceServicer` ke instans server, dan mengikat port `50051`. Munculnya pesan `Server started. Listening on port 50051...` menandakan layanan gRPC telah siap menerima panggilan prosedur jarak jauh dari *client*.

### 2.2. gRPC Client

Berkas `src/grpc/client/client.py` membuat saluran komunikasi tidak terenkripsi (*insecure channel*) menuju `localhost:50051` dan menginstansiasi `SdmServiceStub`. Pada kode pengujian ini dikirimkan dua buah skenario permintaan untuk menguji jalur sukses (*happy path*) dan jalur penanganan galat (*error handling*):
1. Permintaan pertama mengirimkan `SdmRequest(id=1)` (ID yang tersedia di database).
2. Permintaan kedua mengirimkan `SdmRequest(id=10000)` (ID fiktif yang tidak ada di database).

![gRPC Client](Images/04c-grpc-client.png)
* **Analisis & Penjelasan Gambar (`04c-grpc-client.png`):**
  Tangkapan layar hasil eksekusi `python client.py` pada direktori `09/src/grpc/client` memperlihatkan dua baris keluaran yang sesuai dengan kedua skenario uji:
  1. `Sdm Name: Karyawan 1`: Membuktikan bahwa pemanggilan prosedur `stub.GetSdm` untuk `id=1` berhasil mengekstrak data dari SQLite di sisi *server*, menserialisasikannya ke format biner protobuf, dan mendekodekannya kembali di sisi *client*.
  2. `Error: StatusCode.NOT_FOUND User not found`: Membuktikan bahwa mekanisme *exception handling* `grpc.RpcError` bekerja dengan baik dalam menangkap kode status gRPC `NOT_FOUND` yang dikirimkan oleh *server* ketika data tidak ditemukan.

---

## 3. Tugas (`inventaris.db`)

Pada bagian tugas ini, konsep layanan GraphQL dan gRPC diterapkan pada basis data SQLite hasil tugas Pertemuan 8, yaitu **`inventaris.db`**. Basis data tersebut memiliki satu tabel utama bernama **`produk`** dengan struktur skema yang mencakup seluruh tipe data yang dipersyaratkan oleh soal:

| Nama Kolom | Tipe Data SQLite | Keterangan & Tipe Pemetaan |
| :--- | :--- | :--- |
| `id` | `INTEGER PRIMARY KEY` | Kunci utama (*Primary Key*) bertipe bilangan bulat (`int` / `int32`). |
| `kode_produk` | `CHAR(6)` | Kode unik barang sepanjang 6 karakter (`str` / `string`), misal `PRD001`. |
| `nama_produk` | `VARCHAR(50)` | Nama barang bertipe teks panjang variabel (`str` / `string`). |
| `stok` | `INT` | Jumlah ketersediaan stok barang (`int` / `int32`). |
| `harga` | `FLOAT` | Harga satuan barang bertipe bilangan pecahan (`float`). |
| `tersedia` | `BOOLEAN` | Status ketersediaan barang untuk dijual (`bool`). |

Untuk menjaga kebersihan struktur proyek serta mencegah perubahan pada kode bawaan praktikum, seluruh implementasi tugas dikelompokkan secara terpisah ke dalam direktori **`09/src/tugas/`** dengan salinan basis data `inventaris.db` pada masing-masing direktori *server*.

---

### 3.1. Tugas 1 — GraphQL Endpoint & Client (Mengambil Semua Data)

Tujuan dari Tugas 1 adalah membangun *endpoint* GraphQL untuk tabel `produk` pada `inventaris.db` dan membuat program *client* untuk mengambil seluruh rekaman data yang tersimpan di dalamnya.

#### Penjelasan File Tambahan & Kode Sumber

1. **`src/tugas/graphql/server/graphql-server.py`**
   Berkas ini bertugas sebagai penyedia layanan GraphQL untuk basis data inventaris.
   * **Definisi Model ORM (`Produk`):** Kelas `Produk` mewarisi `SQLModel` dengan parameter `table=True` agar terpetakan langsung ke tabel `produk` di dalam `inventaris.db`. Keenam kolom didefinisikan menggunakan *type annotation* Python standar (`int`, `str`, `float`, `bool`).
   * **Definisi Tipe Objek GraphQL (`ProdukType`):** Kelas `ProdukType` yang didekorasi dengan `@strawberry.type` digunakan sebagai kontrak skema keluaran GraphQL. Pemisahan antara kelas tabel `Produk` dan kelas skema `ProdukType` memastikan proses serialisasi tipe data (terutama konversi kolom `BOOLEAN` SQLite) berjalan aman dan eksplisit.
   * **Resolver (`get_produks`) & Root Query (`Query`):** Fungsi `get_produks()` mengeksekusi query `select(Produk)` untuk mengambil seluruh baris tabel `produk` dan mengonversinya menjadi daftar objek `ProdukType`. Root `Query` kemudian mengekspos *field* `produks` yang dapat dipanggil oleh *client*.

   ```python
   import typing
   import strawberry
   from sqlmodel import Field, Session, SQLModel, create_engine, select


   class Produk(SQLModel, table=True):
       id: int | None = Field(default=None, primary_key=True)
       kode_produk: str
       nama_produk: str
       stok: int
       harga: float
       tersedia: bool


   sqlite_file_name = "inventaris.db"
   sqlite_url = f"sqlite:///{sqlite_file_name}"
   engine = create_engine(sqlite_url)


   @strawberry.type
   class ProdukType:
       id: int
       kode_produk: str
       nama_produk: str
       stok: int
       harga: float
       tersedia: bool


   def get_produks() -> typing.List[ProdukType]:
       with Session(engine) as session:
           statement = select(Produk)
           results = session.exec(statement).all()
           return [
               ProdukType(
                   id=p.id,
                   kode_produk=p.kode_produk,
                   nama_produk=p.nama_produk,
                   stok=p.stok,
                   harga=p.harga,
                   tersedia=p.tersedia,
               )
               for p in results
           ]


   @strawberry.type
   class Query:
       produks: typing.List[ProdukType] = strawberry.field(resolver=get_produks)


   schema = strawberry.Schema(query=Query)
   ```

2. **`src/tugas/graphql/client/graphql-client.py`**
   Berkas ini berperan sebagai aplikasi *client* yang mengakses *endpoint* GraphQL `http://localhost:8000/graphql` menggunakan pustaka `gql`.
   * **Penyesuaian Konvensi Penamaan (*Alias*):** Secara bawaan, Strawberry mengonversi nama atribut *snake_case* pada Python (`kode_produk`, `nama_produk`) menjadi *camelCase* pada skema GraphQL (`kodeProduk`, `namaProduk`). Oleh karena itu, di dalam query digunakan sintaks alias GraphQL (`kode_produk: kodeProduk` dan `nama_produk: namaProduk`) agar kunci hasil kembalian tetap konsisten dengan nama kolom asli di basis data.
   * **Eksekusi Sinkron & Iterasi Hasil:** Perintah `client.execute(query)` mengambil seluruh daftar produk dan melooping hasilnya (`for item in result["produks"]`) agar setiap baris produk tercetak rapi baris demi baris di terminal.

   ```python
   from gql import Client, gql
   from gql.transport.aiohttp import AIOHTTPTransport

   transport = AIOHTTPTransport(url="http://localhost:8000/graphql")
   client = Client(transport=transport, fetch_schema_from_transport=True)

   query = gql(
       """
       query {
         produks {
           id
           kode_produk: kodeProduk
           nama_produk: namaProduk
           stok
           harga
           tersedia
         }
       }
   """
   )

   result = client.execute(query)
   for item in result["produks"]:
       print(item)
   ```

#### Hasil Eksekusi Tugas 1 (GraphQL Client)

![Tugas GraphQL Client](Images/05-tugas-graphql-client.png)
* **Analisis & Penjelasan Gambar (`05-tugas-graphql-client.png`):**
  Tangkapan layar di atas memperlihatkan hasil eksekusi perintah `graphql-client.py` pada direktori `09/src/tugas/graphql/client` ketika *server* GraphQL tugas aktif pada port `8000`. Client berhasil mengambil seluruh 5 rekaman data dari tabel `produk` pada `inventaris.db` (`PRD001` Laptop Kerja, `PRD002` Mouse Wireless, `PRD003` Keyboard Mekanikal, `PRD004` Monitor 24 Inch dengan `stok: 0` dan `tersedia: False`, serta `PRD005` Headset USB). Seluruh tipe data kolom tampil akurat sesuai dengan nilai yang tersimpan di dalam SQLite.

---

### 3.2. Tugas 2 — gRPC Service & Client (Mengambil Satu Data)

Tujuan dari Tugas 2 adalah merancang kontrak Protocol Buffers (`service.proto`) untuk seluruh kolom pada tabel `produk`, melakukan kompilasi menjadi stub Python, membangun layanan *gRPC server*, serta membuat *gRPC client* untuk mengambil satu data spesifik berdasarkan `id`.

#### Penjelasan File Tambahan & Kode Sumber

1. **`src/tugas/grpc/server/service.proto`** (dan salinannya pada **`src/tugas/grpc/client/service.proto`**)
   Berkas kontrak Protocol Buffers (`proto3`) dalam paket `inventaris` yang mendefinisikan struktur layanan dan pertukaran pesan:
   * `ProdukService`: Layanan utama yang menyediakan metode unary RPC `GetProduk`, menerima pesan bertipe `ProdukRequest` dan mengembalikan `ProdukResponse`.
   * `ProdukRequest`: Berisi satu field parameter pencarian yaitu `int32 id = 1`.
   * `ProdukResponse`: Memuat seluruh kolom tabel `produk` dengan pemetaan tipe data protobuf yang presisi (`int32` untuk `id` dan `stok`, `string` untuk `kode_produk` dan `nama_produk`, `float` untuk `harga`, serta `bool` untuk `tersedia`).

   ```protobuf
   syntax = "proto3";

   package inventaris;

   service ProdukService {
     rpc GetProduk (ProdukRequest) returns (ProdukResponse);
   }

   message ProdukRequest {
     int32 id = 1;
   }

   message ProdukResponse {
     int32 id = 1;
     string kode_produk = 2;
     string nama_produk = 3;
     int32 stok = 4;
     float harga = 5;
     bool tersedia = 6;
   }
   ```

2. **`src/tugas/grpc/server/server.py`**
   Berkas implementasi layanan backend gRPC yang terhubung langsung ke basis data `inventaris.db`:
   * **Logika Layanan (`ProdukServiceServicer`):** Metode `GetProduk` membuka sesi SQLModel, mencari satu data produk menggunakan `select(Produk).where(Produk.id == request.id).first()`, dan memeriksa keberadaan data. Jika `produk is None`, server mengembalikan kode kesalahan `grpc.StatusCode.NOT_FOUND`. Jika ditemukan, seluruh atribut dari objek ORM `Produk` dipetakan ke dalam pesan `service_pb2.ProdukResponse`.
   * **Konfigurasi Port & Jaringan:** Server didaftarkan pada `ThreadPoolExecutor(max_workers=10)` dan diikat secara eksplisit ke alamat IPv4 lokal `127.0.0.1:50051` (`server.add_insecure_port("127.0.0.1:50051")`) untuk menjamin kestabilan koneksi pada lingkungan Windows.

   ```python
   from concurrent import futures
   import grpc
   from sqlmodel import Field, Session, SQLModel, create_engine, select
   import service_pb2
   import service_pb2_grpc


   class Produk(SQLModel, table=True):
       id: int | None = Field(default=None, primary_key=True)
       kode_produk: str
       nama_produk: str
       stok: int
       harga: float
       tersedia: bool


   sqlite_file_name = "inventaris.db"
   sqlite_url = f"sqlite:///{sqlite_file_name}"
   engine = create_engine(sqlite_url)


   class ProdukServiceServicer(service_pb2_grpc.ProdukServiceServicer):
       def GetProduk(self, request, context):
           with Session(engine) as session:
               statement = select(Produk).where(Produk.id == request.id)
               produk = session.exec(statement).first()
               if produk is None:
                   context.set_code(grpc.StatusCode.NOT_FOUND)
                   context.set_details("Produk tidak ditemukan")
                   return service_pb2.ProdukResponse()
               return service_pb2.ProdukResponse(
                   id=produk.id,
                   kode_produk=produk.kode_produk,
                   nama_produk=produk.nama_produk,
                   stok=produk.stok,
                   harga=produk.harga,
                   tersedia=produk.tersedia,
               )


   def serve():
       server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
       service_pb2_grpc.add_ProdukServiceServicer_to_server(
           ProdukServiceServicer(), server
       )
       server.add_insecure_port("127.0.0.1:50051")
       print("gRPC Server Inventaris berjalan pada port 50051...")
       server.start()
       server.wait_for_termination()


   if __name__ == "__main__":
       serve()
   ```

3. **`src/tugas/grpc/client/client.py`**
   Berkas aplikasi *client* yang memanggil layanan jarak jauh `GetProduk`:
   * **Pemanggilan Stub:** Membuka saluran komunikasi menuju `localhost:50051`, menginstansiasi `ProdukServiceStub`, lalu memanggil prosedur `stub.GetProduk(service_pb2.ProdukRequest(id=1))` untuk meminta satu data spesifik dengan `id = 1`.
   * **Penampilan Hasil & Penanganan Galat:** Seluruh field dari objek `response` (`id`, `kode_produk`, `nama_produk`, `stok`, `harga`, `tersedia`) dicetak secara terstruktur ke layar, dilengkapi blok `try...except grpc.RpcError` untuk menangkap apabila server mengembalikan status kesalahan.

   ```python
   import grpc
   import service_pb2
   import service_pb2_grpc


   def run():
       with grpc.insecure_channel("localhost:50051") as channel:
           stub = service_pb2_grpc.ProdukServiceStub(channel)
           try:
               response = stub.GetProduk(service_pb2.ProdukRequest(id=1))
               print("Data Produk Ditemukan:")
               print(f"  ID          : {response.id}")
               print(f"  Kode Produk : {response.kode_produk}")
               print(f"  Nama Produk : {response.nama_produk}")
               print(f"  Stok        : {response.stok}")
               print(f"  Harga       : {response.harga}")
               print(f"  Tersedia    : {response.tersedia}")
           except grpc.RpcError as e:
               print(f"Error: {e.code()} {e.details()}")


   if __name__ == "__main__":
       run()
   ```

#### Hasil Eksekusi Tugas 2 (Kompilasi Proto & gRPC Client)

![Tugas gRPC Compile](Images/06a-tugas-grpc-compile.png)
* **Analisis & Penjelasan Gambar (`06a-tugas-grpc-compile.png`):**
  Tangkapan layar di atas memperlihatkan tahapan kompilasi file `service.proto` khusus tabel `produk` pada direktori `09/src/tugas/grpc/server` menggunakan perintah `python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. service.proto`. Pengecekan direktori memastikan bahwa modul stub `service_pb2.py` dan `service_pb2_grpc.py` telah berhasil dibangkitkan sesuai definisi enam kolom tabel `produk`.

![Tugas gRPC Client](Images/06b-tugas-grpc-client.png)
* **Analisis & Penjelasan Gambar (`06b-tugas-grpc-client.png`):**
  Tangkapan layar ini menunjukkan rangkaian perintah pada direktori `09/src/tugas/grpc/client`: menyalin `service.proto` dari direktori server (`Copy-Item`), mengompilasinya menjadi stub Python di sisi client, dan menjalankan `client.py`. Hasil keluaran di terminal menampilkan detail lengkap satu data produk yang diminta (`ID: 1`, `Kode Produk: PRD001`, `Nama Produk: Laptop Kerja`, `Stok: 12`, `Harga: 8500000.0`, dan `Tersedia: True`), yang membuktikan bahwa komunikasi biner gRPC antara client dan server untuk seluruh tipe data kolom berhasil berjalan dengan sempurna.

  ---

  













 <p align="center">

**Praktikum Pert 9 — Git dan GitHub**

*Sistem Terdistribusi dan Terdesentralisasi*

</p>