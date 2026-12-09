# Praktikum Pertemuan 10

## Nama : NEISA PUTRI SYIFAUL QOLBY

## Nim : 255410020

## Kelas : Informatika-1

---

# Modul 10 — Instalasi, Konfigurasi, dan Pengujian YugabyteDB di WSL Ubuntu

Dokumentasi lengkap praktik instalasi, konfigurasi lingkungan (*environment*), inisialisasi klaster lokal, pemantauan melalui Web UI, serta pengujian operasi basis data terdistribusi menggunakan antarmuka **YSQL** (PostgreSQL-compatible) dan **YCQL** (Cassandra-compatible) pada **YugabyteDB 2025.2.3.0** di lingkungan Windows Subsystem for Linux (WSL2 Ubuntu).

---

## 1. Spesifikasi Lingkungan & Arsitektur Sistem

* **Sistem Operasi:** WSL2 Ubuntu (Linux `x86_64`)
* **Versi DBMS:** YugabyteDB `2025.2.3.0`
* **Direktori Instalasi:** `~/software/dbms/yugabytedb` (symbolic link ke `~/software/dbms/yugabyte-2025.2.3.0`)
* **Konfigurasi Environment:** `~/env/bash/dbms/yugabytedb` dan `~/.bashrc`
* **Endpoint Layanan Klaster (`127.0.0.1`):**
  * **Master Web UI:** `http://127.0.0.1:7000`
  * **TServer Web UI:** `http://127.0.0.1:9000`
  * **YSQL API (SQL Relasional):** `127.0.0.1:5433`
  * **YCQL API (Wide-Column / CQL):** `127.0.0.1:9042`

---

## 2. Tahap 1 — Pengunduhan & Instalasi Binary YugabyteDB

### 2.1 Verifikasi Paket Unduhan dari Situs Resmi YugabyteDB
Memastikan tautan dan paket rilis resmi YugabyteDB versi `2025.2.3.0` untuk arsitektur Linux `x86_64` sebelum proses pengunduhan.

![Halaman Unduhan YugabyteDB](Images/01-website-download.png)

### 2.2 Pengunduhan Arsip YugabyteDB Menggunakan `wget`
Mengunduh arsip instalasi `yugabyte-2025.2.3.0-linux-x86_64.tar.gz` langsung ke direktori kerja lokal melalui terminal WSL.

![Unduh YugabyteDB dengan wget](Images/02-wget-yugabyte.png)

### 2.3 Ekstraksi Paket Instalasi (`tar`)
Mengekstrak file arsip `.tar.gz` yang telah diunduh untuk mendapatkan seluruh struktur direktori binary, pustaka, dan skrip manajemen YugabyteDB.

![Ekstraksi Paket YugabyteDB](Images/03-tar-extract.png)

### 2.4 Pemindahan Direktori Instalasi ke Subdirektori Manajemen DBMS
Memindahkan hasil ekstraksi `yugabyte-2025.2.3.0` ke direktori terstruktur `~/software/dbms/` agar pengelolaan berbagai sistem basis data tetap rapi.

![Pemindahan Direktori Instalasi](Images/04-mv-subdirektori.png)

### 2.5 Pembuatan *Symbolic Link* (`yugabytedb`)
Membuat *symbolic link* `~/software/dbms/yugabytedb` yang mengarah ke folder versi aktif sehingga jalur akses tetap konsisten apabila dilakukan pembaruan versi di masa mendatang.

![Pembuatan Symbolic Link](Images/05-symlink.png)

### 2.6 Eksekusi Skrip `post_install.sh`
Menjalankan skrip `./bin/post_install.sh` untuk melakukan penyesuaian *library path* dan dependensi internal binary YugabyteDB pada sistem Linux lokal.

![Eksekusi Skrip Post-Install](Images/06-post-install.png)

---

## 3. Tahap 2 — Konfigurasi Batas Resource & Environment Shell

### 3.1 Konfigurasi Batas Resource Sistem (`ulimit`)
Mengatur batas maksimal *open files* (`ulimit -n`) dan *user processes* (`ulimit -u`) agar proses `yb-master` dan `yb-tserver` dapat beroperasi tanpa mengalami kegagalan alokasi sumber daya.

![Konfigurasi Ulimit](Images/07-ulimit-config.png)

### 3.2 Pembuatan File Konfigurasi Environment (`~/env/bash/dbms/yugabytedb`)
Menyusun skrip khusus yang mengekspor variabel `PATH` untuk `~/software/dbms/yugabytedb/bin`, pengaturan `ulimit`, serta `LC_ALL=en_US.UTF-8` dan `LANG=en_US.UTF-8`.

![Konfigurasi Bash Environment](Images/08-bash-env.png)

### 3.3 Integrasi Environment ke dalam `~/.bashrc`
Mendaftarkan pemanggilan file `~/env/bash/dbms/yugabytedb` di dalam `~/.bashrc` agar seluruh konfigurasi aktif secara otomatis setiap kali sesi terminal baru dibuka.

![Integrasi ke Bashrc](Images/09-bashrc-env.png)

---

## 4. Tahap 3 — Inisialisasi & Pemantauan Klaster Lokal

### 4.1 Menjalankan Klaster YugabyteDB (`yugabyted start`)
Memulai layanan klaster node tunggal (*single-node cluster*) pada alamat loopback `127.0.0.1` beserta inisialisasi penyimpanan data lokal.

```bash
yugabyted start --advertise_address=127.0.0.1
```

![Menjalankan Klaster Yugabyted](Images/10-yugabyted-start.png)

### 4.2 Pemeriksaan Status Layanan Klaster (`yugabyted status`)
Memverifikasi bahwa seluruh komponen layanan (`YB-Master`, `YB-TServer`, API YSQL, dan API YCQL) berjalan normal dengan status `Running`.

```bash
yugabyted status
```

![Status Klaster Yugabyted](Images/11-yugabyted-status.png)

### 4.3 Pemantauan Dashboard Utama Web UI (`http://127.0.0.1:7000`)
Memeriksa ringkasan kondisi klaster, jumlah node aktif, faktor replikasi, serta informasi versi melalui antarmuka administrasi berbasis web pada port `7000`.

![Dashboard Utama Web UI](Images/12-web-ui-dashboard.png)

### 4.4 Verifikasi Daftar *Tablet Servers* pada Web UI
Memastikan node `YB-TServer` terdaftar aktif, memiliki status *heartbeat* sehat, dan siap melayani distribusi *tablet* (shard data).

![Daftar Tablet Servers Web UI](Images/13-web-ui-tablet-servers.png)

---

## 5. Tahap 4 — Pengujian API Relasional (YSQL)

### 5.1 Koneksi ke Shell Interaktif `ysqlsh`
Terhubung ke antarmuka baris perintah SQL terdistribusi YugabyteDB menggunakan user default `yugabyte` pada port `5433`.

```bash
ysqlsh -h 127.0.0.1 -p 5433 -U yugabyte
```

![Koneksi ke Shell YSQL](Images/14-ysqlsh-connect.png)

### 5.2 Pembuatan & Aktivasi Database `akademik`
Membuat database relasional baru bernama `akademik` dan mengalihkan sesi aktif ke dalamnya menggunakan perintah `\c akademik`.

```sql
CREATE DATABASE akademik;
\c akademik
```

![Pembuatan Database Akademik](Images/15-ysql-create-database.png)

### 5.3 Pembuatan Tabel Relasional `mahasiswa`
Mendefinisikan skema tabel `mahasiswa` dengan kolom `nim` sebagai *Primary Key* untuk menjamin keunikan identitas setiap record.

```sql
CREATE TABLE mahasiswa (
    nim VARCHAR(15) PRIMARY KEY,
    nama VARCHAR(100) NOT NULL,
    prodi VARCHAR(50),
    angkatan INT
);
```

![Pembuatan Tabel Mahasiswa](Images/16-ysql-create-table.png)

### 5.4 Operasi `INSERT` dan `SELECT` Data Mahasiswa
Menambahkan beberapa baris data mahasiswa ke dalam tabel terdistribusi dan menampilkan seluruh isi tabel untuk memastikan proses penulisan berhasil.

```sql
INSERT INTO mahasiswa VALUES
('220101', 'Budi Santoso', 'Informatika', 2022),
('220102', 'Siti Aminah', 'Sistem Informasi', 2022),
('220103', 'Rizky Pratama', 'Informatika', 2023);

SELECT * FROM mahasiswa;
```

![Insert dan Select Data Mahasiswa](Images/17-ysql-insert-select.png)

### 5.5 Operasi `UPDATE` dan `DELETE` Data Mahasiswa
Menguji pembaruan nilai kolom pada baris tertentu, penghapusan record berdasarkan *Primary Key*, serta verifikasi hasil akhir pembacaan data.

```sql
UPDATE mahasiswa SET angkatan = 2024 WHERE nim = '220103';
DELETE FROM mahasiswa WHERE nim = '220102';
SELECT * FROM mahasiswa;
```

![Update dan Delete Data Mahasiswa](Images/18-ysql-update-delete.png)

### 5.6 Keluar dari Shell `ysqlsh`
Menutup sesi koneksi YSQL dengan meta-command `\q` dan kembali ke prompt terminal WSL Ubuntu.

```sql
\q
```

![Keluar dari Shell YSQL](Images/19-ysqlsh-exit.png)

---

## 6. Tahap 5 — Pengujian API Wide-Column / Semi-Terstruktur (YCQL)

### 6.1 Koneksi ke Shell Interaktif `ycqlsh`
Menghubungkan klien YCQL ke klaster lokal YugabyteDB pada port `9042` yang kompatibel dengan protokol Apache Cassandra CQL.

```bash
ycqlsh 127.0.0.1 9042
```

![Koneksi ke Shell YCQL](Images/20-ycqlsh-connect.png)

### 6.2 Pembuatan & Aktivasi Keyspace `akademik_cql`
Mendefinisikan *keyspace* `akademik_cql` dengan strategi replikasi `SimpleStrategy` (`replication_factor: 1`) serta mengaktifkannya sebagai konteks aktif.

```sql
CREATE KEYSPACE akademik_cql WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1};
USE akademik_cql;
```

![Pembuatan Keyspace YCQL](Images/21-ycql-create-keyspace.png)

### 6.3 Pembuatan & Deskripsi Tabel CQL `mata_kuliah`
Membuat tabel `mata_kuliah` dengan `kode_mk` bertipe `text` sebagai *Primary Key* dan memeriksa definisi struktur tabel menggunakan perintah `DESCRIBE TABLE`.

```sql
CREATE TABLE mata_kuliah (
    kode_mk text PRIMARY KEY,
    nama_mk text,
    sks int,
    dosen text
);
DESCRIBE TABLE mata_kuliah;
```

![Pembuatan dan Deskripsi Tabel YCQL](Images/22-ycql-create-table.png)

### 6.4 Operasi `INSERT` dan `SELECT` Data pada YCQL
Menambahkan dua data mata kuliah ke dalam tabel `mata_kuliah` dan memverifikasi hasilnya melalui kueri `SELECT`.

```sql
INSERT INTO mata_kuliah (kode_mk, nama_mk, sks, dosen) VALUES ('IF401', 'Sistem Terdistribusi', 3, 'Dr. Andi Wijaya');
INSERT INTO mata_kuliah (kode_mk, nama_mk, sks, dosen) VALUES ('IF402', 'Basis Data Lanjut', 3, 'Prof. Ratna Sari');
SELECT * FROM mata_kuliah;
```

![Insert dan Select Data YCQL](Images/23-ycql-insert-select.png)

### 6.5 Keluar dari Shell `ycqlsh`
Mengakhiri sesi shell YCQL menggunakan perintah `EXIT;` untuk kembali ke terminal utama WSL Ubuntu.

```sql
EXIT;
```

![Keluar dari Shell YCQL](Images/24-ycqlsh-exit.png)

---

## 7. Tahap 6 — Penghentian Klaster YugabyteDB

### 7.1 Menghentikan Layanan Klaster (`yugabyted stop`)
Mematikan proses `yb-master` dan `yb-tserver` secara bersih setelah seluruh tahapan pengujian selesai guna menjaga konsistensi data pada penyimpanan lokal.

```bash
yugabyted stop
```

![Menghentikan Klaster Yugabyted](Images/25-yugabyted-stop.png)

## 8. Tugas Tambahan — Sertifikasi Yugabyte University

Sebagai pemenuhan tugas akhir Modul 10, berikut adalah tiga sertifikasi yang telah diselesaikan melalui platform resmi **[Yugabyte University](https://university.yugabyte.com/)**:

### 8.1 Sertifikat 1 — *(Isi Nama Sertifikat Pertama)*
* **Platform:** Yugabyte University
* **Status:** Lulus (*Certified*)

![Sertifikat Yugabyte University 1](<Images/Practitioner Introduction to Distributed SQL.png>)

### 8.2 Sertifikat 2 — *(Isi Nama Sertifikat Kedua)*
* **Platform:** Yugabyte University
* **Status:** Lulus (*Certified*)

![Sertifikat Yugabyte University 2](<Images/Practitioner Introduction to YugabyteDB.png>)

### 8.3 Sertifikat 3 — *(Isi Nama Sertifikat Ketiga)*
* **Platform:** Yugabyte University
* **Status:** Lulus (*Certified*)

![Sertifikat Yugabyte University 3](<Images/Practitioner YugabyteDB Managed Basics.png>)

---















 <p align="center">

**Praktikum Pert 10 — Git dan GitHub**

*Sistem Terdistribusi dan Terdesentralisasi*

</p>