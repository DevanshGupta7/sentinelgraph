from locust import task

from load_tests.scenarios.base import BaseSentinelUser


class SearchUser(BaseSentinelUser):
    """Simulated search workload."""

    @task
    def search_request(self):
        self.post_search()
