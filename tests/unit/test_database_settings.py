"""Unit tests for SentinelGraph's PostgreSQL runtime configuration."""

import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from pydantic import SecretStr, ValidationError

from app.core.config import Settings

# Synthetic credentials for tests only.
DATABASE_URL = (
    "postgresql+psycopg://sg_runtime:unit-test-secret@postgres:5432/sentinelgraph"
)
OVERRIDE_URL = (
    "postgresql+psycopg://sg_runtime:other-test-secret@postgres:5432/sentinelgraph"
)
PRIVILEGED_FIELDS = (
    "POSTGRES_USER",
    "POSTGRES_PASSWORD",
    "POSTGRES_MIGRATOR_USER",
    "POSTGRES_MIGRATOR_PASSWORD",
    "POSTGRES_RUNTIME_USER",
    "POSTGRES_RUNTIME_PASSWORD",
    "MIGRATION_DATABASE_URL",
)


class TestDatabaseSettings(TestCase):
    def setUp(self) -> None:
        environment = patch.dict(os.environ, {})
        environment.start()
        self.addCleanup(environment.stop)
        # Preserve unrelated environment variables and ignore local overrides.
        for key in tuple(os.environ):
            if key.upper() in Settings.model_fields or key.upper() in PRIVILEGED_FIELDS:
                del os.environ[key]

    def test_database_defaults(self) -> None:
        config = Settings(_env_file=None)
        self.assertIsNone(config.DATABASE_URL)
        self.assertEqual(config.DATABASE_POOL_SIZE, 5)
        self.assertEqual(config.DATABASE_MAX_OVERFLOW, 0)
        self.assertEqual(config.DATABASE_POOL_TIMEOUT, 5.0)
        self.assertEqual(config.DATABASE_CONNECT_TIMEOUT, 5)

    def test_existing_application_defaults(self) -> None:
        config = Settings(_env_file=None)
        self.assertEqual(config.APP_NAME, "SentinelGraph")
        self.assertEqual(config.ENVIRONMENT, "development")
        self.assertEqual(config.LOG_LEVEL, "INFO")

    def test_load_runtime_settings_from_environment(self) -> None:
        os.environ.update(
            DATABASE_URL=DATABASE_URL,
            DATABASE_POOL_SIZE="7",
            DATABASE_MAX_OVERFLOW="2",
            DATABASE_POOL_TIMEOUT="0.5",
            DATABASE_CONNECT_TIMEOUT="3",
        )
        config = Settings(_env_file=None)
        self.assertEqual(config.DATABASE_URL, SecretStr(DATABASE_URL))
        self.assertEqual(config.DATABASE_POOL_SIZE, 7)
        self.assertEqual(config.DATABASE_MAX_OVERFLOW, 2)
        self.assertEqual(config.DATABASE_POOL_TIMEOUT, 0.5)
        self.assertEqual(config.DATABASE_CONNECT_TIMEOUT, 3)

    def test_dotenv_loads_all_runtime_fields(self) -> None:
        with TemporaryDirectory() as directory:
            path = Path(directory) / ".env"
            path.write_text(
                f"DATABASE_URL={DATABASE_URL}\n"
                "DATABASE_POOL_SIZE=7\n"
                "DATABASE_MAX_OVERFLOW=2\n"
                "DATABASE_POOL_TIMEOUT=0.5\n"
                "DATABASE_CONNECT_TIMEOUT=3\n",
                encoding="utf-8",
            )
            config = Settings(_env_file=path)
        self.assertEqual(config.DATABASE_URL, SecretStr(DATABASE_URL))
        self.assertEqual(config.DATABASE_POOL_SIZE, 7)
        self.assertEqual(config.DATABASE_MAX_OVERFLOW, 2)
        self.assertEqual(config.DATABASE_POOL_TIMEOUT, 0.5)
        self.assertEqual(config.DATABASE_CONNECT_TIMEOUT, 3)

    def test_environment_overrides_dotenv(self) -> None:
        with TemporaryDirectory() as directory:
            path = Path(directory) / ".env"
            path.write_text(
                f"DATABASE_URL={DATABASE_URL}\nDATABASE_POOL_SIZE=7\n",
                encoding="utf-8",
            )
            os.environ.update(DATABASE_URL=OVERRIDE_URL, DATABASE_POOL_SIZE="9")
            config = Settings(_env_file=path)
        self.assertEqual(config.DATABASE_URL, SecretStr(OVERRIDE_URL))
        self.assertEqual(config.DATABASE_POOL_SIZE, 9)

    def test_explicit_arguments_override_environment(self) -> None:
        os.environ.update(DATABASE_URL=OVERRIDE_URL, DATABASE_POOL_SIZE="9")
        config = Settings(
            _env_file=None,
            DATABASE_URL=SecretStr(DATABASE_URL),
            DATABASE_POOL_SIZE=3,
        )
        self.assertEqual(config.DATABASE_URL, SecretStr(DATABASE_URL))
        self.assertEqual(config.DATABASE_POOL_SIZE, 3)

    def test_optional_database_url_accepts_none(self) -> None:
        os.environ["DATABASE_URL"] = DATABASE_URL
        config = Settings(_env_file=None, DATABASE_URL=None)
        self.assertIsNone(config.DATABASE_URL)

    def test_url_is_masked_in_common_representations(self) -> None:
        config = Settings(_env_file=None, DATABASE_URL=SecretStr(DATABASE_URL))
        url = config.DATABASE_URL
        self.assertIsInstance(url, SecretStr)
        assert url is not None
        self.assertEqual(url.get_secret_value(), DATABASE_URL)
        for output in (str(url), repr(url), repr(config), config.model_dump_json()):
            self.assertNotIn("unit-test-secret", output)

    def test_unknown_dotenv_fields_are_ignored(self) -> None:
        with TemporaryDirectory() as directory:
            path = Path(directory) / ".env"
            path.write_text(
                f"DATABASE_URL={DATABASE_URL}\n"
                + "".join(f"{key}=privileged-test-value\n" for key in PRIVILEGED_FIELDS)
                + "UNRELATED_SETTING=ignored\n",
                encoding="utf-8",
            )
            config = Settings(_env_file=path)
        self.assertEqual(config.DATABASE_URL, SecretStr(DATABASE_URL))
        for key in (*PRIVILEGED_FIELDS, "UNRELATED_SETTING"):
            with self.subTest(key=key):
                self.assertFalse(hasattr(config, key))
                self.assertNotIn(key, config.model_dump())
        self.assertNotIn("privileged-test-value", repr(config))

    def test_privileged_environment_fields_are_not_exposed(self) -> None:
        os.environ.update(dict.fromkeys(PRIVILEGED_FIELDS, "privileged-test-value"))
        config = Settings(_env_file=None)
        for key in PRIVILEGED_FIELDS:
            with self.subTest(key=key):
                self.assertNotIn(key, Settings.model_fields)
                self.assertFalse(hasattr(config, key))
                self.assertNotIn(key, config.model_dump())
        self.assertNotIn("privileged-test-value", config.model_dump_json())

    def test_inclusive_pool_bounds(self) -> None:
        for size, overflow in ((1, 0), (100, 100)):
            with self.subTest(size=size, overflow=overflow):
                config = Settings(
                    _env_file=None,
                    DATABASE_POOL_SIZE=size,
                    DATABASE_MAX_OVERFLOW=overflow,
                )
                self.assertEqual(config.DATABASE_POOL_SIZE, size)
                self.assertEqual(config.DATABASE_MAX_OVERFLOW, overflow)

    def test_positive_timeout_boundaries(self) -> None:
        config = Settings(
            _env_file=None,
            DATABASE_POOL_TIMEOUT=0.01,
            DATABASE_CONNECT_TIMEOUT=1,
        )
        self.assertEqual(config.DATABASE_POOL_TIMEOUT, 0.01)
        self.assertEqual(config.DATABASE_CONNECT_TIMEOUT, 1)

    def test_invalid_numeric_environment_values(self) -> None:
        invalid = {
            "DATABASE_POOL_SIZE": ("0", "-1", "101", "1.5", "invalid"),
            "DATABASE_MAX_OVERFLOW": ("-1", "101", "1.5", "invalid"),
            "DATABASE_POOL_TIMEOUT": ("0", "-1", "inf", "-inf", "nan", "invalid"),
            "DATABASE_CONNECT_TIMEOUT": ("0", "-1", "1.5", "invalid"),
        }
        for field, values in invalid.items():
            for value in values:
                with (
                    self.subTest(field=field, value=value),
                    patch.dict(os.environ, {field: value}),
                ):
                    with self.assertRaises(ValidationError) as error:
                        Settings(_env_file=None)
                    self.assertEqual(error.exception.errors()[0]["loc"], (field,))

    def test_validation_message_hides_raw_input(self) -> None:
        invalid_value = "invalid-sensitive-test-value"
        with (
            patch.dict(os.environ, {"DATABASE_POOL_SIZE": invalid_value}),
            self.assertRaises(ValidationError) as error,
        ):
            Settings(_env_file=None)
        self.assertNotIn(invalid_value, str(error.exception))

    def test_cache_and_import_in_isolated_process(self) -> None:
        # Test the real module cache in another process so clearing it never
        # changes the settings used by other tests in the same pytest session.
        project_root = Path(__file__).resolve().parents[2]
        script = """
import os
from unittest.mock import patch

with (
    patch("socket.socket.connect", side_effect=AssertionError("Unexpected connection")),
    patch("socket.socket.connect_ex", side_effect=AssertionError("Unexpected connection")),
):
    from app.core.config import get_settings, settings

    first = get_settings()
    assert first is settings
    assert first is get_settings()
    assert first.DATABASE_POOL_SIZE == 5
    assert first.DATABASE_URL is not None

    os.environ["DATABASE_POOL_SIZE"] = "9"
    assert get_settings() is first
    assert get_settings().DATABASE_POOL_SIZE == 5

    get_settings.cache_clear()
    second = get_settings()
    assert second is not first
    assert second.DATABASE_POOL_SIZE == 9
    assert second is get_settings()
    assert settings is first
"""
        environment = os.environ.copy()
        environment["PYTHONPATH"] = str(project_root)
        environment["DATABASE_URL"] = DATABASE_URL
        with TemporaryDirectory() as directory:
            result = subprocess.run(
                [sys.executable, "-c", script],
                cwd=directory,
                env=environment,
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
