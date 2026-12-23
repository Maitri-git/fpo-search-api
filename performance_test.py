
import time
import statistics
import httpx

BASE_URL = "http://127.0.0.1:8000"

def benchmark(endpoint, params=None):
    times = []

    # Warm-up request
    httpx.get(endpoint, params=params)

    for i in range(10):
        start = time.perf_counter()

        response = httpx.get(endpoint, params=params)

        end = time.perf_counter()

        response.raise_for_status()
        times.append((end - start) * 1000)

    print("\nEndpoint:", endpoint)
    print("Requests:", len(times))
    print("Average:", round(statistics.mean(times), 2), "ms")
    print("Median:", round(statistics.median(times), 2), "ms")
    print("Fastest:", round(min(times), 2), "ms")
    print("Slowest:", round(max(times), 2), "ms")


if __name__ == "__main__":
    benchmark(
        f"{BASE_URL}/fpos/",
        {"limit": 20}
    )

    benchmark(
        f"{BASE_URL}/fpos/",
        {"q": "Mango", "limit": 20}
    )

    benchmark(
        f"{BASE_URL}/fpos/",
        {
            "state": "Gujarat",
            "min_members": 500,
            "limit": 20
        }
    )
