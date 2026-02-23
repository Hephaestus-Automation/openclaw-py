"""Tests for CLI module."""

from typer.testing import CliRunner

from openclaw.cli import app
from openclaw.infra.constants import VERSION

runner = CliRunner()


class TestMainCLI:
    def test_version(self):
        result = runner.invoke(app, ["--version"])
        assert result.exit_code == 0
        assert VERSION in result.output

    def test_help(self):
        result = runner.invoke(app, ["--help"])
        assert result.exit_code == 0
        assert "OpenClaw" in result.output

    def test_gateway_help(self):
        result = runner.invoke(app, ["gateway", "--help"])
        assert result.exit_code == 0
        assert "start" in result.output
        assert "stop" in result.output
        assert "status" in result.output

    def test_channel_help(self):
        result = runner.invoke(app, ["channel", "--help"])
        assert result.exit_code == 0
        assert "list" in result.output
        assert "add" in result.output

    def test_agent_help(self):
        result = runner.invoke(app, ["agent", "--help"])
        assert result.exit_code == 0
        assert "list" in result.output

    def test_config_help(self):
        result = runner.invoke(app, ["config", "--help"])
        assert result.exit_code == 0
        assert "show" in result.output


class TestGatewayCommands:
    def test_gateway_start(self):
        result = runner.invoke(app, ["gateway", "start"])
        assert result.exit_code == 0
        assert "Not implemented" in result.output

    def test_gateway_stop(self):
        result = runner.invoke(app, ["gateway", "stop"])
        assert result.exit_code == 0
        assert "Not implemented" in result.output

    def test_gateway_status(self):
        result = runner.invoke(app, ["gateway", "status"])
        assert result.exit_code == 0
        assert "Not implemented" in result.output


class TestChannelCommands:
    def test_channel_list(self):
        result = runner.invoke(app, ["channel", "list"])
        assert result.exit_code == 0
        assert "Not implemented" in result.output

    def test_channel_add(self):
        result = runner.invoke(app, ["channel", "add", "telegram", "--token", "test"])
        assert result.exit_code == 0
        assert "Not implemented" in result.output


class TestAgentCommands:
    def test_agent_list(self):
        result = runner.invoke(app, ["agent", "list"])
        assert result.exit_code == 0
        assert "Not implemented" in result.output


class TestConfigCommands:
    def test_config_show(self):
        result = runner.invoke(app, ["config", "show"])
        assert result.exit_code == 0
        assert "Not implemented" in result.output
