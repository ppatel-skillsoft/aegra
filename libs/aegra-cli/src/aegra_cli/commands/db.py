"""Database migration commands for Aegra."""

import subprocess
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel

console = Console()


def get_aegra_api_package_dir() -> Path:
    """Get the directory of the installed aegra_api package.

    Returns:
        Path to the aegra_api package directory containing alembic.ini

    Raises:
        RuntimeError: If aegra_api package is not installed or alembic.ini not found
    """
    try:
        import aegra_api

        # Get the package directory
        package_dir = Path(aegra_api.__file__).parent

        # Check if alembic.ini exists in the package
        alembic_ini = package_dir / "alembic.ini"
        if not alembic_ini.exists():
            raise RuntimeError(
                f"alembic.ini not found in {package_dir}. "
                "The aegra-api package may not be properly installed."
            )

        return package_dir
    except ImportError as e:
        raise RuntimeError(
            "aegra-api package is not installed. Install it with: pip install aegra-api"
        ) from e


@click.group()
def db():
    """Database migration commands.

    Manage database migrations using Alembic.
    These commands are wrappers around common Alembic operations.
    """
    pass


@db.command()
def upgrade():
    """Apply all pending migrations.

    Runs 'alembic upgrade head' to apply all pending migrations
    and bring the database schema up to date.

    Example:

        aegra db upgrade
    """
    console.print(
        Panel(
            "[bold green]Upgrading database to latest migration[/bold green]",
            title="[bold]Database Upgrade[/bold]",
            border_style="green",
        )
    )

    try:
        # Get the aegra-api package directory
        package_dir = get_aegra_api_package_dir()

        cmd = [sys.executable, "-m", "alembic", "upgrade", "head"]
        console.print(f"[dim]Running: {' '.join(cmd)}[/dim]")
        console.print(f"[dim]Working directory: {package_dir}[/dim]\n")

        result = subprocess.run(cmd, cwd=package_dir, check=False)
        if result.returncode == 0:
            console.print("\n[bold green]Database upgraded successfully![/bold green]")
        else:
            console.print(
                f"\n[bold red]Error:[/bold red] Alembic upgrade failed "
                f"with exit code {result.returncode}"
            )
        sys.exit(result.returncode)
    except RuntimeError as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        sys.exit(1)
    except FileNotFoundError:
        console.print(
            "[bold red]Error:[/bold red] Alembic is not installed.\n"
            "Install it with: [cyan]pip install alembic[/cyan]"
        )
        sys.exit(1)
    except KeyboardInterrupt:
        console.print("\n[yellow]Operation cancelled by user.[/yellow]")
        sys.exit(1)


@db.command()
@click.argument("revision", default="-1")
def downgrade(revision: str):
    """Downgrade database to a previous revision.

    Runs 'alembic downgrade' with the specified revision.
    Use '-1' to downgrade by one revision, or specify a revision hash.

    Arguments:

        REVISION: Target revision (default: -1 for one step back)

    Examples:

        aegra db downgrade          # Downgrade by one revision

        aegra db downgrade -2       # Downgrade by two revisions

        aegra db downgrade base     # Downgrade to initial state

        aegra db downgrade abc123   # Downgrade to specific revision
    """
    console.print(
        Panel(
            f"[bold yellow]Downgrading database to revision: {revision}[/bold yellow]",
            title="[bold]Database Downgrade[/bold]",
            border_style="yellow",
        )
    )

    if revision == "base":
        console.print("[yellow]Warning:[/yellow] Downgrading to 'base' will remove all migrations!")

    try:
        # Get the aegra-api package directory
        package_dir = get_aegra_api_package_dir()

        cmd = [sys.executable, "-m", "alembic", "downgrade", revision]
        console.print(f"[dim]Running: {' '.join(cmd)}[/dim]")
        console.print(f"[dim]Working directory: {package_dir}[/dim]\n")

        result = subprocess.run(cmd, cwd=package_dir, check=False)
        if result.returncode == 0:
            console.print("\n[bold green]Database downgraded successfully![/bold green]")
        else:
            console.print(
                f"\n[bold red]Error:[/bold red] Alembic downgrade failed "
                f"with exit code {result.returncode}"
            )
        sys.exit(result.returncode)
    except RuntimeError as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        sys.exit(1)
    except FileNotFoundError:
        console.print(
            "[bold red]Error:[/bold red] Alembic is not installed.\n"
            "Install it with: [cyan]pip install alembic[/cyan]"
        )
        sys.exit(1)
    except KeyboardInterrupt:
        console.print("\n[yellow]Operation cancelled by user.[/yellow]")
        sys.exit(1)


@db.command()
def current():
    """Show current migration version.

    Displays the current revision that the database is at.
    Useful for checking which migrations have been applied.

    Example:

        aegra db current
    """
    console.print(
        Panel(
            "[bold cyan]Checking current database revision[/bold cyan]",
            title="[bold]Database Current[/bold]",
            border_style="cyan",
        )
    )

    try:
        # Get the aegra-api package directory
        package_dir = get_aegra_api_package_dir()

        cmd = [sys.executable, "-m", "alembic", "current"]
        console.print(f"[dim]Running: {' '.join(cmd)}[/dim]")
        console.print(f"[dim]Working directory: {package_dir}[/dim]\n")

        result = subprocess.run(cmd, cwd=package_dir, check=False)
        if result.returncode == 0:
            console.print("\n[bold green]Current revision displayed above.[/bold green]")
        else:
            console.print(
                f"\n[bold red]Error:[/bold red] Alembic current failed "
                f"with exit code {result.returncode}"
            )
        sys.exit(result.returncode)
    except RuntimeError as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        sys.exit(1)
    except FileNotFoundError:
        console.print(
            "[bold red]Error:[/bold red] Alembic is not installed.\n"
            "Install it with: [cyan]pip install alembic[/cyan]"
        )
        sys.exit(1)
    except KeyboardInterrupt:
        console.print("\n[yellow]Operation cancelled by user.[/yellow]")
        sys.exit(1)


@db.command()
@click.option(
    "--verbose",
    "-v",
    is_flag=True,
    default=False,
    help="Show detailed migration information.",
)
def history(verbose: bool):
    """Show migration history.

    Displays the list of migrations in the Alembic history.
    Use --verbose for more detailed information.

    Examples:

        aegra db history            # Show migration history

        aegra db history --verbose  # Show detailed history
    """
    console.print(
        Panel(
            "[bold cyan]Displaying migration history[/bold cyan]",
            title="[bold]Database History[/bold]",
            border_style="cyan",
        )
    )

    try:
        # Get the aegra-api package directory
        package_dir = get_aegra_api_package_dir()

        cmd = [sys.executable, "-m", "alembic", "history"]
        if verbose:
            cmd.append("--verbose")
        console.print(f"[dim]Running: {' '.join(cmd)}[/dim]")
        console.print(f"[dim]Working directory: {package_dir}[/dim]\n")

        result = subprocess.run(cmd, cwd=package_dir, check=False)
        if result.returncode == 0:
            console.print("\n[bold green]Migration history displayed above.[/bold green]")
        else:
            console.print(
                f"\n[bold red]Error:[/bold red] Alembic history failed "
                f"with exit code {result.returncode}"
            )
        sys.exit(result.returncode)
    except RuntimeError as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        sys.exit(1)
    except FileNotFoundError:
        console.print(
            "[bold red]Error:[/bold red] Alembic is not installed.\n"
            "Install it with: [cyan]pip install alembic[/cyan]"
        )
        sys.exit(1)
    except KeyboardInterrupt:
        console.print("\n[yellow]Operation cancelled by user.[/yellow]")
        sys.exit(1)
