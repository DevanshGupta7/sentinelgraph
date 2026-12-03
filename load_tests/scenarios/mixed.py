from locust import task

from load_tests.scenarios.base import BaseSentinelUser


class MixedUser(BaseSentinelUser):
    """Mixed endpoint workload."""

    @task(1)
    def health_check(self):
        self.get_health()

    @task(7)
    def search_request(self):
        self.post_search()

    @task(2)
    def expensive_request(self):
        self.post_expensive()
