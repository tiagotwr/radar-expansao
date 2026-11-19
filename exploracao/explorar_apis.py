"""Exploração das APIs do IBGE e do Banco Central (Etapa 2).

Script descartável de análise: não faz parte do pipeline em src/.
Só lê as APIs e gera estatísticas; não grava em banco.

Uso: python explorar_apis.py <pasta_cache> <saida.json>
"""
import json
import sys
import time
from datetime import date
from pathlib import Path

import pandas as pd
import requests

IBGE = "https://servicodados.ibge.gov.br/api"
BCB = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{}/dados"
CACHE = Path(sys.argv[1])
CACHE.mkdir(parents=True, exist_ok=True)
SAIDA = Path(sys.argv[2])
MISSING = {"-", "..", "...", "X", "", None}


def get(url, params=None, chave=None, tentativas=3):
    arq = CACHE / f"{chave}.json" if chave else None
    if arq and arq.exists():
        return json.loads(arq.read_text(encoding="utf-8"))
    for i in range(tentativas):
        try:
            r = requests.get(url, params=params, timeout=60)
            r.raise_for_status()
            dados = r.json()
            if arq:
                arq.write_text(json.dumps(dados), encoding="utf-8")
            return dados
        except Exception as e:  # noqa: BLE001
            print(f"  erro {url} ({e}), tentativa {i + 1}", flush=True)
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"falhou: {url}")


def periodos(agregado):
    return [p["id"] for p in get(f"{IBGE}/v3/agregados/{agregado}/periodos", chave=f"per_{agregado}")]


def serie_municipios(agregado, variavel, anos, ufs):
    """Uma chamada por UF (todos os anos pedidos juntos). Devolve DataFrame longo."""
    linhas = []
    per = "|".join(anos)
    for uf in ufs:
        url = f"{IBGE}/v3/agregados/{agregado}/periodos/{per}/variaveis/{variavel}"
        dados = get(url, params={"localidades": f"N6[N3[{uf}]]"}, chave=f"ag{agregado}_v{variavel}_uf{uf}_{anos[0]}_{anos[-1]}_{len(anos)}")
        for res in dados[0]["resultados"]:
            for s in res["series"]:
                for ano, valor in s["serie"].items():
                    linhas.append((int(s["localidade"]["id"]), int(ano), valor))
    df = pd.DataFrame(linhas, columns=["municipio_id", "ano", "valor_raw"])
    df["ausente"] = df["valor_raw"].isin(MISSING)
    df["valor"] = pd.to_numeric(df["valor_raw"].where(~df["ausente"]), errors="coerce")
    return df


def bcb(codigo, ini, fim):
    # janelas de no máximo 10 anos
    return get(BCB.format(codigo), params={"formato": "json", "dataInicial": ini, "dataFinal": fim}, chave=f"bcb_{codigo}_{ini[-4:]}_{fim[-4:]}".replace("/", ""))


def main():
    out = {}
    hoje = date.today()

    # --- Localidades
    muns = get(f"{IBGE}/v1/localidades/municipios", chave="municipios")
    def uf_de(m):
        # alguns municípios vêm com microrregiao nula: usa a hierarquia nova (região imediata)
        if m.get("microrregiao"):
            return m["microrregiao"]["mesorregiao"]["UF"]
        return m["regiao-imediata"]["regiao-intermediaria"]["UF"]

    dim = pd.DataFrame(
        [
            {
                "municipio_id": m["id"],
                "municipio": m["nome"],
                "uf_id": uf_de(m)["id"],
                "uf": uf_de(m)["sigla"],
                "regiao": uf_de(m)["regiao"]["nome"],
            }
            for m in muns
        ]
    )
    out["municipios_sem_microrregiao"] = sum(1 for m in muns if not m.get("microrregiao"))
    out["n_municipios"] = len(dim)
    out["n_ufs"] = int(dim["uf_id"].nunique())
    ufs = sorted(dim["uf_id"].unique().tolist())

    # --- Períodos
    p_pop, p_pib, p_ipca = periodos(6579), periodos(5938), periodos(7060)
    out["periodos_pop"] = p_pop
    out["periodos_pib"] = p_pib
    out["ipca_inicio_fim"] = [p_ipca[0], p_ipca[-1]]

    # --- População: último ano, -5 e -10 (quando existirem)
    ult_pop = p_pop[-1]
    # só considera anos que de fato têm dados municipais; testa do mais novo para o mais antigo
    cand = []
    for ano in reversed(p_pop):
        t = serie_municipios(6579, 9324, [ano], [31])  # teste leve com MG
        if t["valor"].notna().sum() > 0:
            cand.append(ano)
        if len(cand) >= 1:
            break
    pop_fim = cand[0]
    out["pop_ultimo_ano_com_dado_mg"] = pop_fim
    # 2021 (base antiga), 2024 a 2026 (base Censo 2022) e o próprio Censo 2022
    anos_pop = [a for a in ["2016", "2021", "2024", "2025", "2026"] if a in p_pop]
    out["anos_pop_usados"] = anos_pop
    pop = serie_municipios(6579, 9324, anos_pop, ufs)
    censo = serie_municipios(4714, 93, ["2022"], ufs)
    area = serie_municipios(4714, 6318, ["2022"], ufs)
    pop = pd.concat([pop, censo], ignore_index=True)
    out["pop_total_por_ano"] = {int(k): float(v) for k, v in pop.groupby("ano")["valor"].sum().items()}
    out["pop_n_validos_por_ano"] = {int(k): int(v) for k, v in pop.groupby("ano")["valor"].count().items()}

    # --- PIB: último ano e -5
    pib_fim = p_pib[-1]
    anos_pib = sorted({pib_fim, str(int(pib_fim) - 5)} & set(p_pib))
    out["anos_pib_usados"] = anos_pib
    pib = serie_municipios(5938, 37, anos_pib, ufs)

    # --- Qualidade
    q = {}
    for nome, df in (("pop", pop), ("pib", pib)):
        por_ano = df.groupby("ano").agg(linhas=("valor", "size"), ausentes=("ausente", "sum"), validos=("valor", "count")).reset_index()
        q[nome] = por_ano.to_dict("records")
        q[nome + "_valores_raw_nao_numericos"] = sorted({str(v) for v in df.loc[df["ausente"], "valor_raw"]})
    out["qualidade"] = q

    # --- Indicadores municipais
    ano_p = int(pop_fim)
    ano_g = int(pib_fim)
    base = dim.copy()
    p_atual = pop[pop["ano"] == ano_p].set_index("municipio_id")["valor"].rename("pop_atual")
    # população do ano do PIB (2023) não existe: interpola (média geométrica) entre Censo 2022 e estimativa 2024
    p22 = pop[pop["ano"] == 2022].set_index("municipio_id")["valor"]
    p24 = pop[pop["ano"] == 2024].set_index("municipio_id")["valor"]
    p_g = ((p22 * p24) ** 0.5).rename("pop_ano_pib")
    ar = area.set_index("municipio_id")["valor"].rename("area_km2")
    base = base.join(ar, on="municipio_id")
    pib_a = pib[pib["ano"] == ano_g].set_index("municipio_id")["valor"].rename("pib_mil")
    pib_5 = pib[pib["ano"] == ano_g - 5].set_index("municipio_id")["valor"].rename("pib_mil_5a")
    base = base.join(p_atual, on="municipio_id").join(p_g, on="municipio_id").join(pib_a, on="municipio_id").join(pib_5, on="municipio_id")
    base["pib_per_capita"] = base["pib_mil"] * 1000 / base["pop_ano_pib"]
    # crescimento populacional ~5 anos (ano atual vs ano atual-5 mais próximo disponível)
    # base consistente com o Censo 2022: Censo 2022 vs estimativa mais recente
    ano_ref = 2022
    out["ano_ref_crescimento"] = ano_ref
    # comparação para mostrar a quebra de série: 2021 (base antiga) vs 2024 (base censo)
    a21 = pop[pop["ano"] == 2021].set_index("municipio_id")["valor"]
    out["quebra_serie_cresc_2021_2024_aa_mediana"] = float((((p24 / a21) ** (1 / 3) - 1) * 100).median())
    out["quebra_serie_cresc_2024_2026_aa_mediana"] = float((((p_atual / p24) ** (1 / 2) - 1) * 100).median())
    out["quebra_serie_extremos_2021_2026"] = [float(x) for x in (((p_atual / a21) ** (1 / 5) - 1) * 100).quantile([0.01, 0.99])]
    out["quebra_serie_extremos_2022_2026"] = [float(x) for x in (((p_atual / p22) ** (1 / 4) - 1) * 100).quantile([0.01, 0.99])]
    base["sem_pib"] = base["pib_mil"].isna()
    out["municipios_sem_pib"] = base.loc[base["sem_pib"], ["municipio", "uf"]].to_dict("records")
    base["dens"] = base["pop_atual"] / base["area_km2"]
    if ano_ref:
        p_ref = pop[pop["ano"] == ano_ref].set_index("municipio_id")["valor"].rename("pop_ref")
        base = base.join(p_ref, on="municipio_id")
        anos_dif = ano_p - ano_ref
        base["cresc_pop_aa"] = ((base["pop_atual"] / base["pop_ref"]) ** (1 / anos_dif) - 1) * 100
    base["pib_cresc_5a_pct"] = (base["pib_mil"] / base["pib_mil_5a"] - 1) * 100
    base.to_csv(SAIDA.with_suffix(".municipios.csv"), index=False, encoding="utf-8")

    def desc(s):
        d = s.describe(percentiles=[0.1, 0.25, 0.5, 0.75, 0.9, 0.99])
        return {k: (None if pd.isna(v) else float(v)) for k, v in d.items()}

    out["desc"] = {c: desc(base[c]) for c in ["pop_atual", "pib_per_capita", "cresc_pop_aa"]}
    out["total_pop"] = float(base["pop_atual"].sum())

    faixas = pd.cut(base["pop_atual"], [0, 20_000, 50_000, 100_000, 500_000, 1_000_000, 1e9], labels=["<20k", "20-50k", "50-100k", "100-500k", "500k-1M", ">1M"])
    base["faixa"] = faixas
    out["por_faixa"] = (
        base.groupby("faixa", observed=True)
        .agg(n=("municipio_id", "size"), pop=("pop_atual", "sum"), pibpc_mediana=("pib_per_capita", "median"), cresc_mediana=("cresc_pop_aa", "median"))
        .reset_index()
        .astype({"faixa": str})
        .to_dict("records")
    )
    out["por_regiao"] = (
        base.groupby("regiao")
        .agg(n=("municipio_id", "size"), pop=("pop_atual", "sum"), pibpc_mediana=("pib_per_capita", "median"), cresc_mediana=("cresc_pop_aa", "median"))
        .reset_index()
        .to_dict("records")
    )
    out["por_uf"] = (
        base.groupby("uf")
        .agg(n=("municipio_id", "size"), pop=("pop_atual", "sum"), pibpc_mediana=("pib_per_capita", "median"), cresc_mediana=("cresc_pop_aa", "median"))
        .reset_index()
        .to_dict("records")
    )

    # --- Teste de candidatas por vertical (ilustrativo)
    med_pibpc = base["pib_per_capita"].median()
    med_cresc = base["cresc_pop_aa"].median()
    media_fx = base[(base["pop_atual"] >= 100_000) & (base["pop_atual"] <= 500_000)]
    p75 = media_fx["pib_per_capita"].quantile(0.75)
    academia = base[(base["pop_atual"].between(100_000, 500_000)) & (base["pib_per_capita"] >= p75)]
    farmacia = base[(base["pop_atual"].between(50_000, 300_000)) & (base["cresc_pop_aa"] >= med_cresc) & (base["pib_per_capita"] <= med_pibpc)]
    crescendo = base[(base["pop_atual"].between(100_000, 500_000)) & (base["cresc_pop_aa"] >= base["cresc_pop_aa"].quantile(0.75))]
    out["verticais"] = {
        "mediana_pibpc_brasil": float(med_pibpc),
        "mediana_cresc_aa_brasil": float(med_cresc),
        "p75_pibpc_100_500k": float(p75),
        "n_100_500k": int(len(media_fx)),
        "academia_premium": {"n": int(len(academia)), "por_regiao": academia["regiao"].value_counts().to_dict(), "top5": academia.sort_values("pib_per_capita", ascending=False).head(5)[["municipio", "uf", "pop_atual", "pib_per_capita", "cresc_pop_aa"]].to_dict("records")},
        "farmacia_popular": {"n": int(len(farmacia)), "por_regiao": farmacia["regiao"].value_counts().to_dict(), "top5": farmacia.sort_values("cresc_pop_aa", ascending=False).head(5)[["municipio", "uf", "pop_atual", "pib_per_capita", "cresc_pop_aa"]].to_dict("records")},
        "media_cidade_crescendo": {"n": int(len(crescendo)), "por_regiao": crescendo["regiao"].value_counts().to_dict(), "top5": crescendo.sort_values("cresc_pop_aa", ascending=False).head(5)[["municipio", "uf", "pop_atual", "pib_per_capita", "cresc_pop_aa"]].to_dict("records")},
    }

    # --- Macro
    ini = f"01/01/{hoje.year - 9}"
    fim = hoje.strftime("%d/%m/%Y")
    selic = pd.DataFrame(bcb(432, ini, fim))
    cambio = pd.DataFrame(bcb(10813, ini, fim))
    for df in (selic, cambio):
        df["data"] = pd.to_datetime(df["data"], format="%d/%m/%Y")
        df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    out["selic"] = {"n": len(selic), "ini": str(selic["data"].min().date()), "fim": str(selic["data"].max().date()), "ultimo": float(selic["valor"].iloc[-1]), "min": float(selic["valor"].min()), "max": float(selic["valor"].max()), "mudancas": int((selic["valor"].diff().fillna(0) != 0).sum())}
    out["cambio"] = {"n": len(cambio), "ini": str(cambio["data"].min().date()), "fim": str(cambio["data"].max().date()), "ultimo": float(cambio["valor"].iloc[-1]), "min": float(cambio["valor"].min()), "max": float(cambio["valor"].max())}
    s_m = selic.set_index("data")["valor"].resample("ME").last()
    c_m = cambio.set_index("data")["valor"].resample("ME").mean()
    macro = pd.concat([s_m.rename("selic"), c_m.rename("cambio")], axis=1)

    ipca = get(f"{IBGE}/v3/agregados/7060/periodos/{'|'.join(p_ipca)}/variaveis/63", params={"localidades": "N1[all]", "classificacao": "315[7169]"}, chave="ipca")
    serie = ipca[0]["resultados"][0]["series"][0]["serie"]
    ip = pd.Series({pd.Period(k, "M").to_timestamp("M"): pd.to_numeric(v, errors="coerce") for k, v in serie.items()}, name="ipca_mensal")
    macro = macro.join(ip, how="outer")
    macro.index.name = "mes"
    macro.to_csv(SAIDA.with_suffix(".macro.csv"), encoding="utf-8")
    ult12 = macro.dropna(subset=["selic"]).tail(13)
    out["macro_ultimos"] = {
        "selic_12m_atras": float(ult12["selic"].iloc[0]),
        "selic_atual": float(ult12["selic"].iloc[-1]),
        "cambio_12m_atras": float(ult12["cambio"].iloc[0]),
        "cambio_atual": float(ult12["cambio"].iloc[-1]),
        "ipca_acum_12m": float(((1 + ip.tail(12) / 100).prod() - 1) * 100),
        "ipca_acum_12m_anterior": float(((1 + ip.iloc[-24:-12] / 100).prod() - 1) * 100) if len(ip) >= 24 else None,
        "ipca_ultimo_mes": str(ip.index[-1].date()),
        "ipca_n": int(ip.notna().sum()),
    }
    SAIDA.write_text(json.dumps(out, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print("ok", flush=True)


if __name__ == "__main__":
    main()
