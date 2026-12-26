"""Valida a base de bateria e gera os resumos para o Power BI."""
import sys
import unicodedata
from pathlib import Path
import pandas as pd

SAIDA = Path(__file__).resolve().parents[1] / "dados" / "processados"
CADASTRO = Path(__file__).resolve().parents[1] / "cadastro"
CHAVE = ["ano", "grupo", "id_escola", "id_jurado"]


def normalizar(texto):
    """Ignora acentos, maiúsculas e espaços extras."""
    sem_acento = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return " ".join(sem_acento.lower().split())


def aplicar_ids(tabela, arquivo, coluna):
    """Acrescenta o ID e troca o nome pela grafia oficial do cadastro."""
    cad = pd.read_csv(CADASTRO / arquivo, sep=";", encoding="utf-8-sig").fillna("")
    ids, oficiais = {}, {}
    for _, r in cad.iterrows():
        oficiais[r[f"id_{coluna}"]] = r[coluna]
        for nome in [r[coluna], *r["apelidos"].split("|")]:
            if nome:
                ids[normalizar(nome)] = r[f"id_{coluna}"]
    achados = tabela[coluna].map(lambda n: ids.get(normalizar(n)))
    if achados.isna().any():
        novos = sorted(set(tabela.loc[achados.isna(), coluna].astype(str)))
        sys.exit(f"Nomes fora de cadastro/{arquivo}: {novos}")
    if f"id_{coluna}" in tabela:
        errados = tabela[f"id_{coluna}"].notna() & (tabela[f"id_{coluna}"] != achados)
        if errados.any():
            sys.exit(f"id_{coluna} não confere com o nome: {sorted(set(tabela.loc[errados, coluna]))}")
    tabela[f"id_{coluna}"] = achados
    tabela[coluna] = achados.map(oficiais)


def carregar(caminho):
    notas = pd.read_excel(caminho, "notas")
    apont = pd.read_excel(caminho, "apontamentos")
    for tabela in (notas, apont):
        aplicar_ids(tabela, "escolas.csv", "escola")
        aplicar_ids(tabela, "jurados.csv", "jurado")
    if notas.duplicated(CHAVE).any():
        sys.exit("Há notas duplicadas.")
    if notas["nota"].isna().any() or not notas["nota"].between(0, 10).all():
        sys.exit("Há notas vazias ou inválidas.")
    cruzado = apont.merge(notas[CHAVE], on=CHAVE, how="left", indicator=True)
    if (cruzado["_merge"] != "both").any():
        sys.exit("Há apontamentos sem nota correspondente.")
    return notas, apont


def resumir(notas, apont):
    base = ["ano", "grupo", "id_escola", "escola"]
    validas = notas[notas["descartada"] != "sim"]
    escolas = (validas.assign(perdido=10 - validas["nota"])
               .groupby(base, as_index=False)
               .agg(total=("nota", "sum"), pontos_perdidos=("perdido", "sum"))
               .round(2))
    qtd = apont.groupby(base).size().rename("apontamentos").reset_index()
    escolas = escolas.merge(qtd, on=base, how="left").fillna({"apontamentos": 0})
    problemas = (apont.groupby(["ano", "grupo", "categoria", "naipe", "momento"])
                 .size().rename("apontamentos").reset_index()
                 .sort_values("apontamentos", ascending=False))
    return {"resumo_escolas": escolas, "resumo_problemas": problemas,
            "base_notas": notas, "base_apontamentos": apont}


if __name__ == "__main__":
    caminho = sys.argv[1] if len(sys.argv) > 1 else "dados/brutos/base_bateria.xlsx"
    SAIDA.mkdir(parents=True, exist_ok=True)
    for nome, tabela in resumir(*carregar(caminho)).items():
        tabela.to_csv(SAIDA / f"{nome}.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")
        if nome.startswith("resumo"):
            print(f"\n== {nome} ==\n{tabela.to_string(index=False)}")
