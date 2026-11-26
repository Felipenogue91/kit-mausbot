"""Partes comuns do ciclo diário do kit: perfil, fuso, pasta do dia e leitura de arquivos de dados.

Só biblioteca padrão (Python 3.11+). Funciona no Linux, no Mac e no Windows.
"""
from __future__ import annotations

import datetime as dt
import json
import os
from pathlib import Path

try:
    import tomllib
except ImportError:  # Python < 3.11
    tomllib = None
from zoneinfo import ZoneInfo

HOME = Path.home()
PERFIL = Path(os.environ.get("KIT_MAUSBOT_PERFIL", HOME / ".config/kit-mausbot/perfil.toml"))
LISTAS = Path(os.environ.get("KIT_MAUSBOT_LISTAS", HOME / ".config/kit-mausbot/ticktick-listas.json"))
BASE = Path(os.environ.get("CICLO_SAIDA", HOME / ".local/state/ciclo-diario"))


def perfil() -> dict:
    if tomllib is None:
        return {}
    try:
        with open(PERFIL, "rb") as f:
            return tomllib.load(f)
    except (OSError, ValueError):
        return {}


def fuso_nome() -> str:
    return str((perfil().get("dono") or {}).get("fuso") or "")


def fuso() -> dt.tzinfo:
    """Fuso do perfil. Sem perfil, ou no Windows sem o pacote tzdata, vale o do computador."""
    nome = fuso_nome()
    if nome:
        try:
            return ZoneInfo(nome)
        except Exception:
            pass
    return dt.datetime.now().astimezone().tzinfo


def agora() -> dt.datetime:
    return dt.datetime.now(fuso())


def hoje() -> str:
    return agora().date().isoformat()


def pasta_do_dia(dia: str | None = None) -> Path:
    return BASE / (dia or hoje())


def expandir(caminho: str) -> Path:
    return Path(os.path.expanduser(os.path.expandvars(caminho)))


def ler_dados(caminho: Path):
    """TOML, JSON ou YAML (YAML só se o PyYAML estiver instalado). Levanta erro com mensagem curta."""
    suf = caminho.suffix.lower()
    if suf == ".toml":
        if tomllib is None:
            raise RuntimeError("precisa do Python 3.11+ para ler TOML")
        with open(caminho, "rb") as f:
            return tomllib.load(f)
    if suf == ".json":
        return json.loads(caminho.read_text(encoding="utf-8"))
    if suf in (".yaml", ".yml"):
        try:
            import yaml  # type: ignore
        except ImportError:
            raise RuntimeError(f"{caminho.name}: para YAML instale o PyYAML, ou use .toml")
        return yaml.safe_load(caminho.read_text(encoding="utf-8"))
    raise RuntimeError(f"formato não suportado: {caminho.name}")


def gravar_json(caminho: Path, dado) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    tmp = caminho.with_suffix(caminho.suffix + f".tmp{os.getpid()}")
    tmp.write_text(json.dumps(dado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, caminho)


def ler_json(caminho: Path, padrao=None):
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return padrao
