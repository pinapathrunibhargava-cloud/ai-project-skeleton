import httpx
import pytest
import respx

from ai_project_skeleton.client import APIClient


@pytest.mark.asyncio
@respx.mock
async def test_successful_request():
    respx.get("https://example.com/tickets").mock(
        return_value=httpx.Response(200, json={"status": "success"})
    )

    client = APIClient(base_url="https://example.com", retry_delay=0)
    result = await client.get("/tickets")

    assert result == {"status": "success"}


@pytest.mark.asyncio
@respx.mock
async def test_correct_endpoint():
    route = respx.get("https://example.com/tickets").mock(
        return_value=httpx.Response(200, json={"id": 1})
    )

    client = APIClient(base_url="https://example.com", retry_delay=0)
    await client.get("/tickets")

    assert route.called


def test_timeout_configuration():
    client = APIClient(timeout=5)

    assert client.timeout == 5


@pytest.mark.asyncio
@respx.mock
async def test_retry_after_server_error():
    route = respx.get("https://example.com/tickets").mock(
        side_effect=[
            httpx.Response(500),
            httpx.Response(200, json={"status": "recovered"}),
        ]
    )

    client = APIClient(base_url="https://example.com", retry_delay=0)
    result = await client.get("/tickets")

    assert result == {"status": "recovered"}
    assert route.call_count == 2


@pytest.mark.asyncio
@respx.mock
async def test_retry_after_timeout():
    route = respx.get("https://example.com/tickets").mock(
        side_effect=[
            httpx.ReadTimeout("Request timed out"),
            httpx.Response(200, json={"status": "recovered"}),
        ]
    )

    client = APIClient(base_url="https://example.com", retry_delay=0)
    result = await client.get("/tickets")

    assert result == {"status": "recovered"}
    assert route.call_count == 2


@pytest.mark.asyncio
@respx.mock
async def test_stops_after_retry_limit():
    route = respx.get("https://example.com/tickets").mock(
        return_value=httpx.Response(500)
    )

    client = APIClient(
        base_url="https://example.com",
        max_retries=2,
        retry_delay=0,
    )

    with pytest.raises(httpx.HTTPStatusError):
        await client.get("/tickets")

    assert route.call_count == 3


@pytest.mark.asyncio
@respx.mock
async def test_does_not_retry_not_found():
    route = respx.get("https://example.com/tickets").mock(
        return_value=httpx.Response(404)
    )

    client = APIClient(base_url="https://example.com", retry_delay=0)

    with pytest.raises(httpx.HTTPStatusError):
        await client.get("/tickets")

    assert route.call_count == 1


@pytest.mark.asyncio
@respx.mock
async def test_raises_after_all_retries_exhausted():
    route = respx.get("https://example.com/tickets").mock(
        side_effect=httpx.ConnectError("Connection failed")
    )

    client = APIClient(
        base_url="https://example.com",
        max_retries=2,
        retry_delay=0,
    )

    with pytest.raises(httpx.ConnectError):
        await client.get("/tickets")

    assert route.call_count == 3
