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