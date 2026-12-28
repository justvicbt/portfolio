"""La commande python -m paddock : aide sans argument, refus d'une commande inconnue."""
import subprocess
import sys


def paddock(*args):
    return subprocess.run([sys.executable, "-m", "paddock", *args], capture_output=True, text=True)


def test_help_lists_every_command():
    out = paddock()
    assert out.returncode == 0
    for commande in ("charger", "strategie", "undercut", "pneus", "carte", "tableau", "rejeu", "exporter", "actualiser"):
        assert commande in out.stdout


def test_unknown_command_fails():
    assert paddock("nimporte").returncode == 2


def test_command_options_reach_the_module():
    out = paddock("charger", "-h")
    assert out.returncode == 0 and "--sans-telemetrie" in out.stdout
