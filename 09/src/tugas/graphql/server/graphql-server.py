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