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