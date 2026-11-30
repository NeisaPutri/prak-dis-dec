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