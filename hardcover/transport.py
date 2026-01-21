import os
from gql import Client, gql
import ssl
import certifi
from gql.transport.aiohttp import AIOHTTPTransport
from dotenv import load_dotenv

load_dotenv()
class TransportLayer:
    def __init__(self):
        self.transport = AIOHTTPTransport(
            url="https://api.hardcover.app/v1/graphql",
            headers={"Authorization": f"Bearer {os.getenv('HARDCOVER_API_KEY')}"},
            ssl=ssl.create_default_context(cafile=certifi.where())
        )
        self.client = Client(transport=self.transport, fetch_schema_from_transport=False)
    
    def execute(self, query, variables=None):
        return self.client.execute(gql(query), variable_values=variables)

