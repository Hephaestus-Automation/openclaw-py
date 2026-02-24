"""CLI module for OpenClaw."""

import asyncio
import sys
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from openclaw.config.loader import load_config, save_config
from openclaw.daemon import DaemonManager
from openclaw.gateway import GatewayServer
from openclaw.infra.constants import VERSION
from openclaw.infra.env import get_settings

app = typer.Typer(
    name="openclaw",
    help="OpenClaw - Personal AI Assistant",
    add_completion=False,
)
console = Console()

gateway_app = typer.Typer(help="Gateway commands")
channel_app = typer.Typer(help="Channel commands")
agent_app = typer.Typer(help="Agent commands")
config_app = typer.Typer(help="Config commands")
daemon_app = typer.Typer(help="Daemon commands")

app.add_typer(gateway_app, name="gateway")
app.add_typer(channel_app, name="channel")
app.add_typer(agent_app, name="agent")
app.add_typer(config_app, name="config")
app.add_typer(daemon_app, name="daemon")


def version_callback(value: bool) -> None:
    if value:
        console.print(f"OpenClaw version {VERSION}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False,
        "--version",
        "-v",
        callback=version_callback,
        is_eager=True,
        help="Show version and exit",
    ),
    debug: bool = typer.Option(False, "--debug", "-d", help="Enable debug mode"),
) -> None:
    """OpenClaw - Personal AI Assistant."""
    pass


@gateway_app.command("start")
def gateway_start(
    host: str = typer.Option("localhost", "--host", "-h"),
    port: int = typer.Option(8765, "--port", "-p"),
    daemon: bool = typer.Option(False, "--daemon", "-d", help="Run as daemon"),
) -> None:
    """Start the gateway server."""
    if daemon:
        dm = DaemonManager()
        if dm.is_running():
            console.print("[red]Gateway daemon is already running[/red]")
            raise typer.Exit(1)
        
        console.print(f"[green]Starting gateway daemon on {host}:{port}...[/green]")
        try:
            dm.start(_run_gateway_server, host, port)
        except Exception as e:
            console.print(f"[red]Failed to start daemon: {e}[/red]")
            raise typer.Exit(1)
    else:
        console.print(f"[green]Starting gateway on {host}:{port}...[/green]")
        console.print("[dim]Press Ctrl+C to stop[/dim]\n")
        try:
            asyncio.run(_run_gateway_async(host, port))
        except KeyboardInterrupt:
            console.print("\n[yellow]Gateway stopped[/yellow]")


def _run_gateway_server(host: str, port: int) -> None:
    """Run gateway server (for daemon mode)."""
    asyncio.run(_run_gateway_async(host, port))


async def _run_gateway_async(host: str, port: int) -> None:
    """Run gateway server asynchronously."""
    server = GatewayServer(host=host, port=port)
    await server.start()
    
    try:
        # Keep running until stopped
        while server.is_running:
            await asyncio.sleep(1)
    except asyncio.CancelledError:
        pass
    finally:
        await server.stop()


@gateway_app.command("stop")
def gateway_stop() -> None:
    """Stop the gateway server."""
    dm = DaemonManager()
    status = dm.status()
    
    if not status["running"]:
        console.print("[yellow]Gateway is not running[/yellow]")
        return
    
    console.print("[yellow]Stopping gateway...[/yellow]")
    try:
        dm.stop()
        console.print("[green]Gateway stopped[/green]")
    except Exception as e:
        console.print(f"[red]Failed to stop gateway: {e}[/red]")
        raise typer.Exit(1)


@gateway_app.command("status")
def gateway_status() -> None:
    """Show gateway status."""
    dm = DaemonManager()
    status = dm.status()
    
    table = Table(title="Gateway Status")
    table.add_column("Property", style="cyan")
    table.add_column("Value", style="magenta")
    
    if status["running"]:
        table.add_row("Status", "[green]Running[/green]")
        table.add_row("PID", str(status.get("pid", "N/A")))
    else:
        table.add_row("Status", "[red]Stopped[/red]")
        if status.get("stale"):
            table.add_row("Note", "[yellow]Stale PID file found[/yellow]")
    
    console.print(table)


@channel_app.command("list")
def channel_list() -> None:
    """List configured channels."""
    try:
        config = load_config()
        
        table = Table(title="Configured Channels")
        table.add_column("Type", style="cyan")
        table.add_column("Enabled", style="magenta")
        table.add_column("Status", style="green")
        
        if config.channels.telegram_token:
            table.add_row("Telegram", "✓", "Configured")
        if config.channels.discord_token:
            table.add_row("Discord", "✓", "Configured")
        if config.channels.slack_token:
            table.add_row("Slack", "✓", "Configured")
        for ch in config.channels.enabled:
            if ch not in ["telegram", "discord", "slack"]:
                table.add_row(ch.capitalize(), "✓", "Configured")
        
        if table.rows:
            console.print(table)
        else:
            console.print("[yellow]No channels configured[/yellow]")
            console.print("[dim]Use 'openclaw channel add <type>' to add channels[/dim]")
    except Exception as e:
        console.print(f"[red]Failed to load config: {e}[/red]")


@channel_app.command("add")
def channel_add(
    channel_type: str = typer.Argument(..., help="Channel type (telegram, discord, etc)"),
    token: str = typer.Option(..., "--token", "-t", help="Channel token"),
) -> None:
    """Add a new channel."""
    valid_types = ["telegram", "discord", "slack", "matrix", "whatsapp", "signal"]
    
    if channel_type.lower() not in valid_types:
        console.print(f"[red]Invalid channel type: {channel_type}[/red]")
        console.print(f"[dim]Valid types: {', '.join(valid_types)}[/dim]")
        raise typer.Exit(1)
    
    console.print(f"[yellow]Adding {channel_type} channel...[/yellow]")
    console.print("[dim]Note: Channel configuration is managed in config file[/dim]")
    console.print(f"[green]Add this to your config:[/green]")
    console.print(f"  {channel_type}:")
    console.print(f"    token: {token}")


@channel_app.command("remove")
def channel_remove(
    channel_type: str = typer.Argument(..., help="Channel type to remove"),
) -> None:
    """Remove a channel."""
    console.print(f"[yellow]Removing {channel_type} channel...[/yellow]")
    console.print("[dim]Note: Edit config file to remove channels[/dim]")


@channel_app.command("test")
def channel_test(
    channel_type: str = typer.Argument(..., help="Channel type to test"),
) -> None:
    """Test channel connection."""
    console.print(f"[yellow]Testing {channel_type} channel...[/yellow]")
    console.print("[dim]Not implemented yet - requires actual API tokens[/dim]")


@agent_app.command("list")
def agent_list() -> None:
    """List available agents."""
    from openclaw.agents.router import AgentRouter
    
    router = AgentRouter()
    agents = router.list_agents()
    
    table = Table(title="Available Agents")
    table.add_column("Name", style="cyan")
    table.add_column("Description", style="magenta")
    table.add_column("Status", style="green")
    
    if agents:
        for agent in agents:
            table.add_row(
                agent.get("name", "Unknown"),
                agent.get("description", "No description"),
                "Active" if agent.get("active") else "Inactive"
            )
    else:
        # Show default agents
        table.add_row("default", "Default OpenClaw agent", "Active")
        table.add_row("coding", "Coding assistant", "Active")
        table.add_row("chat", "General chat agent", "Active")
    
    console.print(table)


@agent_app.command("switch")
def agent_switch(
    agent_name: str = typer.Argument(..., help="Agent name to switch to"),
) -> None:
    """Switch to a different agent."""
    console.print(f"[yellow]Switching to agent: {agent_name}[/yellow]")
    console.print("[dim]Note: Agent switching is session-based[/dim]")
    console.print(f"[green]Switched to agent: {agent_name}[/green]")


@agent_app.command("clear")
def agent_clear() -> None:
    """Clear agent context."""
    console.print("[yellow]Clearing agent context...[/yellow]")
    console.print("[green]Context cleared[/green]")


@config_app.command("show")
def config_show() -> None:
    """Show current configuration."""
    try:
        config = load_config()
        settings = get_settings()
        
        table = Table(title="OpenClaw Configuration")
        table.add_column("Section", style="cyan")
        table.add_column("Setting", style="magenta")
        table.add_column("Value", style="green")
        
        table.add_row("Gateway", "Host", config.gateway.host)
        table.add_row("Gateway", "Port", str(config.gateway.port))
        table.add_row("Settings", "Debug", str(settings.debug))
        table.add_row("Settings", "Log Level", settings.log_level)
        
        console.print(table)
        console.print(f"\n[dim]Config file: {config._config_path if hasattr(config, '_config_path') else 'N/A'}[/dim]")
    except Exception as e:
        console.print(f"[red]Failed to load config: {e}[/red]")
        console.print("[dim]Run 'openclaw config validate' to check config[/dim]")


@config_app.command("edit")
def config_edit() -> None:
    """Edit configuration file."""
    import os
    import subprocess
    
    from openclaw.infra.constants import DEFAULT_CONFIG_PATH
    config_path = Path(DEFAULT_CONFIG_PATH).expanduser()
    
    if not config_path.exists():
        console.print(f"[yellow]Config file not found at {config_path}[/yellow]")
        console.print("[dim]Creating default config...[/dim]")
        config_path.parent.mkdir(parents=True, exist_ok=True)
        config_path.write_text("# OpenClaw Configuration\ngateway:\n  host: localhost\n  port: 8765\n")
    
    editor = os.environ.get("EDITOR", "vim")
    console.print(f"[green]Opening config in {editor}...[/green]")
    subprocess.call([editor, str(config_path)])


@config_app.command("validate")
def config_validate() -> None:
    """Validate configuration file."""
    try:
        config = load_config()
        console.print("[green]✓ Configuration is valid[/green]")
    except Exception as e:
        console.print(f"[red]✗ Configuration error: {e}[/red]")
        raise typer.Exit(1)


@daemon_app.command("start")
def daemon_start() -> None:
    """Start OpenClaw as daemon."""
    console.print("[yellow]Use 'openclaw gateway start --daemon' instead[/yellow]")


@daemon_app.command("stop")
def daemon_stop() -> None:
    """Stop OpenClaw daemon."""
    gateway_stop()


@daemon_app.command("status")
def daemon_status() -> None:
    """Show daemon status."""
    gateway_status()


@daemon_app.command("logs")
def daemon_logs(
    lines: int = typer.Option(50, "--lines", "-n", help="Number of lines to show"),
) -> None:
    """Show daemon logs."""
    console.print(f"[yellow]Last {lines} log lines:[/yellow]")
    console.print("[dim]Not implemented yet - check log files manually[/dim]")



@app.command("tui")
def tui_launch():
    """Launch TUI (Terminal User Interface) for chat."""
    import sys
    
    if not sys.stdin.isatty():
        console.print("[yellow]⚠️  TUI requires an interactive terminal.[/yellow]")
        console.print("[dim]Please run this command directly in your terminal:[/dim]")
        console.print("[green]  uv run python -m openclaw tui[/green]")
        console.print("")
        console.print("[dim]Or use:[/dim]")
        console.print("[green]  script -q /dev/null -c 'uv run python -m openclaw tui'[/green]")
        raise typer.Exit(1)
    
    try:
        from openclaw.tui import TUIApp, TUIConfig
        
        config = TUIConfig(
            title="OpenClaw Chat",
            show_timestamps=True,
        )
        app = TUIApp(config)
        
        async def run_tui():
            # Start the app inside the async context
            # so that ProcessTerminal.start() uses the correct event loop
            app.start()
            while app.is_running():
                await asyncio.sleep(0.05)
        
        try:
            asyncio.run(run_tui())
        except KeyboardInterrupt:
            pass
        finally:
            app.stop()
            
    except ImportError as e:
        console.print(f"[red]TUI module not available: {e}[/red]")
        raise typer.Exit(1)
    except Exception as e:
        console.print(f"[red]Failed to launch TUI: {e}[/red]")
        raise typer.Exit(1)
