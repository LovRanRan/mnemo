from uuid import UUID

from httpx import AsyncClient


async def test_generates_request_id_header(client: AsyncClient) -> None:
    response = await client.get("/health")

    assert response.status_code == 200
    request_id = response.headers["x-request-id"]
    assert UUID(request_id)


async def test_reuses_incoming_request_id_header(client: AsyncClient) -> None:
    request_id = "trace-123"

    response = await client.get("/health", headers={"X-Request-ID": request_id})

    assert response.status_code == 200
    assert response.headers["x-request-id"] == request_id
