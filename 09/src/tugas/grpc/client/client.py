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