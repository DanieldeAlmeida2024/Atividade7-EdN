"""Escrita de dados fictícios em CSV; caminho independente do cwd."""
import argparse
import csv
import tempfile
from pathlib import Path

ARQUIVO_PADRAO = Path(__file__).resolve().parents[1] / "dados_pessoais.csv"
CABECALHOS = ("Nome", "Idade", "Cidade")
AMOSTRA = [
    {"Nome": "Ana Silva", "Idade": 28, "Cidade": "São Paulo"},
    {"Nome": "Bruno Costa", "Idade": 35, "Cidade": "Rio de Janeiro"},
    {"Nome": "Carla Mendes", "Idade": 42, "Cidade": "Belo Horizonte"},
]

def validar_pessoa(pessoa, linha):
    erro = f"Linha {linha}: pessoa inválida."
    if not isinstance(pessoa, dict):
        raise ValueError(erro)
    for campo in ("Nome", "Cidade"):
        texto = pessoa.get(campo)
        if not isinstance(texto, str) or not texto.strip():
            raise ValueError(erro)
    idade = pessoa.get("Idade")
    if type(idade) not in (int, str):
        raise ValueError(erro)
    try:
        idade = int(idade)
    except ValueError:
        raise ValueError(erro) from None
    if not 0 <= idade <= 130:
        raise ValueError(erro)


def escrever_csv(destino: Path, pessoas=AMOSTRA) -> int:
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    # Escrita transacional: dados inválidos não truncam um CSV existente.
    temporario = None
    try:
        with tempfile.NamedTemporaryFile("w", newline="", encoding="utf-8",
                                         dir=destino.parent, prefix=f".{destino.name}.",
                                         suffix=".tmp", delete=False) as arquivo:
            temporario = Path(arquivo.name)
            escritor = csv.DictWriter(arquivo, fieldnames=CABECALHOS)
            escritor.writeheader()
            total = 0
            for total, pessoa in enumerate(pessoas, start=1):
                validar_pessoa(pessoa, total + 1)
                escritor.writerow(pessoa)
        temporario.replace(destino)
        return total
    finally:
        if temporario is not None:
            temporario.unlink(missing_ok=True)

def main():
    parser = argparse.ArgumentParser(description="Escrever exemplo CSV.")
    parser.add_argument("--arquivo", type=Path, default=ARQUIVO_PADRAO)
    args = parser.parse_args()
    try:
        total = escrever_csv(args.arquivo)
    except (OSError, ValueError) as erro:
        parser.error(str(erro))
    print(f"Escritos {total} registros em {args.arquivo}")

if __name__ == "__main__":
    main()
