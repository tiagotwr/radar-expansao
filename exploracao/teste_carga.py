"""Teste de capacidade: carga completa (bronze, silver e gold) em um Postgres local.

Descartável: serve para medir tamanho, tempo e validar os SQL de sql/.
Não faz parte do pipeline em src/.

Uso: DATABASE_URL=postgresql://... python teste_carga.py <pasta_sql> <saida.json>
"""
import json
import math
import os
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path

import psycopg
import requests
from psycopg.types.json import Jsonb

IBGE = "https://servicodados.ibge.gov.br/api"
BCB = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{}/dados"
SQLDIR = Path(sys.argv[1])
SAIDA = Path(sys.argv[2])
AUSENTE = {"-", "..", "...", "X", "", None}
CNAES = {
    117471: "47.71-7 Comércio varejista de produtos farmacêuticos para uso humano e veterinário",
    117856: "93.13-1 Atividades de condicionamento físico",
}
tempos, contagens = {}, {}


def get(url, params=None, tentativas=3):
    for i in range(tentativas):
        try:
            r = requests.get(url, params=params, timeout=120)
            r.raise_for_status()
            return r.json()
        except Exception as e:  # noqa: BLE001
            print(f"  erro {url} {params} ({e}), tentativa {i + 1}", flush=True)
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"falhou: {url}")


def num(raw, traco_zero=False):
    if raw == "-" and traco_zero:
        return 0
    if raw in AUSENTE:
        return None
    return float(raw)


def bronze(cur, tabela, endpoint, params, body):
    cur.execute(
        f"insert into bronze.{tabela} (endpoint, parametros, resposta) values (%s, %s, %s) returning id",
        (endpoint, Jsonb(params), Jsonb(body)),
    )
    return cur.fetchone()[0]


def ibge_series(body):
    for var in body:
        for res in var["resultados"]:
            for s in res["series"]:
                for per, raw in s["serie"].items():
                    yield int(s["localidade"]["id"]), per, raw


def ibge_por_uf(cur, ufs, agregado, variavel, periodos, classificacao=None):
    """Uma chamada por UF, todos os períodos juntos. Devolve [(bronze_id, municipio, periodo, raw)]."""
    out = []
    per = "|".join(periodos)
    endpoint = f"/v3/agregados/{agregado}/periodos/{per}/variaveis/{variavel}"
    for uf in ufs:
        params = {"localidades": f"N6[N3[{uf}]]"}
        if classificacao:
            params["classificacao"] = classificacao
        body = get(f"{IBGE}{endpoint}", params)
        bid = bronze(cur, "ibge_raw", endpoint, params, body)
        out += [(bid, m, p, raw) for m, p, raw in ibge_series(body)]
    return out


def periodos(agregado):
    return [p["id"] for p in get(f"{IBGE}/v3/agregados/{agregado}/periodos")]


def copiar(cur, tabela, colunas, linhas):
    with cur.copy(f"copy {tabela} ({', '.join(colunas)}) from stdin") as cp:
        for l in linhas:
            cp.write_row(l)
    contagens[tabela] = len(linhas)


def fase(nome):
    class _F:
        def __enter__(self):
            self.t = time.perf_counter()

        def __exit__(self, *a):
            tempos[nome] = round(time.perf_counter() - self.t, 1)
            print(f"[{nome}] {tempos[nome]}s", flush=True)

    return _F()


def main():
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=False) as conn:
        cur = conn.cursor()

        with fase("ddl"):
            for f in sorted(SQLDIR.glob("0*.sql")):
                cur.execute(f.read_text(encoding="utf-8"))
            conn.commit()

        with fase("dimensoes"):
            muns = get(f"{IBGE}/v1/localidades/municipios")
            bronze(cur, "ibge_raw", "/v1/localidades/municipios", {}, muns)

            def uf_de(m):
                if m.get("microrregiao"):
                    return m["microrregiao"]["mesorregiao"]["UF"]
                return m["regiao-imediata"]["regiao-intermediaria"]["UF"]

            regs, ests, dm = {}, {}, []
            for m in muns:
                uf = uf_de(m)
                regs[uf["regiao"]["id"]] = (uf["regiao"]["id"], uf["regiao"]["nome"], uf["regiao"]["sigla"])
                ests[uf["id"]] = (uf["id"], uf["sigla"], uf["nome"], uf["regiao"]["id"])
                dm.append((m["id"], m["nome"], uf["id"]))
            copiar(cur, "silver.dim_regiao", ["regiao_id", "nome", "sigla"], list(regs.values()))
            copiar(cur, "silver.dim_estado", ["uf_id", "sigla", "nome", "regiao_id"], list(ests.values()))
            copiar(cur, "silver.dim_municipio", ["municipio_id", "nome", "uf_id"], dm)
            d, fim, cal = date(1999, 1, 1), date(2026, 12, 31), []
            while d <= fim:
                cal.append((d, d.year, d.month, (d.month - 1) // 3 + 1))
                d += timedelta(days=1)
            copiar(cur, "silver.dim_calendario", ["data", "ano", "mes", "trimestre"], cal)
            conn.commit()
        ufs = sorted(ests)

        with fase("populacao"):
            p6579 = periodos(6579)
            est = ibge_por_uf(cur, ufs, 6579, 9324, p6579)
            censo = ibge_por_uf(cur, ufs, 4714, 93, ["2022"])
            linhas = [(m, int(p), "estimativa", None if (v := num(r)) is None else int(v), b) for b, m, p, r in est]
            linhas += [(m, int(p), "censo", None if (v := num(r)) is None else int(v), b) for b, m, p, r in censo]
            copiar(cur, "silver.fato_populacao", ["municipio_id", "ano", "origem", "populacao", "bronze_id"], linhas)
            area = ibge_por_uf(cur, ufs, 4714, 6318, ["2022"])
            for b, m, p, r in area:
                cur.execute("update silver.dim_municipio set area_km2 = %s where municipio_id = %s", (num(r), m))
            cresc = ibge_por_uf(cur, ufs, 4709, 10605, ["2022"])
            copiar(cur, "silver.fato_crescimento_censo", ["municipio_id", "ano_final", "taxa_aa_pct", "bronze_id"],
                   [(m, int(p), num(r), b) for b, m, p, r in cresc])
            conn.commit()

        with fase("pib"):
            pib = ibge_por_uf(cur, ufs, 5938, 37, periodos(5938))
            copiar(cur, "silver.fato_pib", ["municipio_id", "ano", "pib_mil_reais", "bronze_id"],
                   [(m, int(p), num(r), b) for b, m, p, r in pib])
            conn.commit()

        with fase("cempre"):
            linhas = []
            for tab in (6450, 9528):
                for cid, desc in CNAES.items():
                    rows = ibge_por_uf(cur, ufs, tab, 706, periodos(tab), f"12762[{cid}]")
                    for b, m, p, r in rows:
                        v = num(r, traco_zero=True)
                        linhas.append((m, int(p), cid, desc, str(tab), None if v is None else int(v), b))
            copiar(cur, "silver.fato_unidades_locais",
                   ["municipio_id", "ano", "cnae_id", "cnae_descricao", "serie", "unidades", "bronze_id"], linhas)
            conn.commit()

        with fase("macro"):
            macro = {}
            hoje = date.today().strftime("%d/%m/%Y")
            for ind, cod in (("selic", 432), ("cambio", 10813)):
                for ini, fim_ in (("01/01/1999", "31/12/2008"), ("01/01/2009", "31/12/2018"), ("01/01/2019", hoje)):
                    params = {"formato": "json", "dataInicial": ini, "dataFinal": fim_}
                    body = get(BCB.format(cod), params)
                    bid = bronze(cur, "bcb_raw", f"/dados/serie/bcdata.sgs.{cod}/dados", params, body)
                    for x in body:
                        macro[(ind, datetime.strptime(x["data"], "%d/%m/%Y").date())] = (num(x["valor"]), bid)
            per = periodos(7060)
            ep = f"/v3/agregados/7060/periodos/{'|'.join(per)}/variaveis/63"
            params = {"localidades": "N1[all]", "classificacao": "315[7169]"}
            body = get(f"{IBGE}{ep}", params)
            bid = bronze(cur, "ibge_raw", ep, params, body)
            for var in body:
                for res in var["resultados"]:
                    for s in res["series"]:
                        for k, raw in s["serie"].items():
                            macro[("ipca", date(int(k[:4]), int(k[4:]), 1))] = (num(raw), bid)
            copiar(cur, "silver.fato_macro", ["indicador", "data", "valor", "bronze_id"],
                   [(i, d, v, b) for (i, d), (v, b) in macro.items()])
            conn.commit()

        with fase("gold"):
            cur.execute("truncate gold.indicadores_municipio, gold.contexto_macro")
            cur.execute("""
            insert into gold.indicadores_municipio
              (municipio_id, municipio, uf, regiao, populacao, ano_populacao, pib_mil_reais, ano_pib,
               populacao_pib, populacao_pib_interpolada, pib_per_capita,
               crescimento_estrutural_aa, crescimento_recente_aa)
            with
            ap as (select max(ano) ano from silver.fato_populacao where origem='estimativa' and populacao is not null),
            apib as (select max(ano) ano from silver.fato_pib where pib_mil_reais is not null),
            base as (
              select m.municipio_id, m.nome, e.sigla uf, r.nome regiao,
                     pa.populacao, pa.ano ano_pop,
                     pib.pib_mil_reais, pib.ano ano_pib,
                     pe.populacao pop_est_pib,
                     sqrt(c.populacao::numeric * e24.populacao) pop_interp,
                     c.populacao pop_censo,
                     cc.taxa_aa_pct
              from silver.dim_municipio m
              join silver.dim_estado e using (uf_id)
              join silver.dim_regiao r using (regiao_id)
              cross join ap cross join apib
              left join silver.fato_populacao pa on pa.municipio_id=m.municipio_id and pa.origem='estimativa' and pa.ano=ap.ano
              left join silver.fato_pib pib on pib.municipio_id=m.municipio_id and pib.ano=apib.ano
              left join silver.fato_populacao pe on pe.municipio_id=m.municipio_id and pe.origem='estimativa' and pe.ano=apib.ano
              left join silver.fato_populacao c on c.municipio_id=m.municipio_id and c.origem='censo' and c.ano=2022
              left join silver.fato_populacao e24 on e24.municipio_id=m.municipio_id and e24.origem='estimativa' and e24.ano=2024
              left join silver.fato_crescimento_censo cc on cc.municipio_id=m.municipio_id and cc.ano_final=2022
            )
            select municipio_id, nome, uf, regiao, populacao, ano_pop, pib_mil_reais, ano_pib,
                   coalesce(pop_est_pib, pop_interp),
                   (pop_est_pib is null and pop_interp is not null),
                   pib_mil_reais*1000/nullif(coalesce(pop_est_pib, pop_interp),0),
                   taxa_aa_pct,
                   case when pop_censo > 0 and populacao is not null and ano_pop > 2022
                        then (power(populacao::numeric/pop_censo, 1.0/(ano_pop-2022)) - 1) * 100 end
            from base
            """)
            cur.execute("""
            insert into gold.contexto_macro (mes, selic_meta, cambio_medio, ipca_mensal, ipca_12m)
            with s as (select date_trunc('month', data)::date mes, (array_agg(valor order by data desc))[1] v
                       from silver.fato_macro where indicador='selic' group by 1),
            c as (select date_trunc('month', data)::date mes, avg(valor) v
                  from silver.fato_macro where indicador='cambio' group by 1),
            i as (select data mes, valor v from silver.fato_macro where indicador='ipca'),
            meses as (select mes from s union select mes from c union select mes from i)
            select m.mes, s.v, c.v, i.v,
                   case when count(i.v) over w = 12 then (exp(sum(ln(1 + i.v/100)) over w) - 1) * 100 end
            from meses m left join s using (mes) left join c using (mes) left join i using (mes)
            window w as (order by m.mes rows between 11 preceding and current row)
            """)
            conn.commit()

        with fase("medicao"):
            cur.execute("analyze")
            cur.execute("select pg_database_size(current_database())")
            tam_banco = cur.fetchone()[0]
            cur.execute("""
              select n.nspname, c.relname, c.reltuples::bigint, pg_total_relation_size(c.oid), pg_relation_size(c.oid)
              from pg_class c join pg_namespace n on n.oid=c.relnamespace
              where c.relkind='r' and n.nspname in ('bronze','silver','gold') order by 4 desc""")
            tabelas = [dict(schema=a, tabela=b, linhas=int(c), total_bytes=d, dados_bytes=e) for a, b, c, d, e in cur.fetchall()]
            cur.execute("select count(*), sum(octet_length(resposta::text)), sum(pg_column_size(resposta)) from bronze.ibge_raw")
            bi = cur.fetchone()
            cur.execute("select count(*), sum(octet_length(resposta::text)), sum(pg_column_size(resposta)) from bronze.bcb_raw")
            bb = cur.fetchone()
            cur.execute("select count(*), count(pib_per_capita), count(crescimento_estrutural_aa), count(crescimento_recente_aa), "
                        "count(*) filter (where populacao_pib_interpolada) from gold.indicadores_municipio")
            g1 = cur.fetchone()
            cur.execute("select count(*), count(selic_meta), count(cambio_medio), count(ipca_mensal), count(ipca_12m), min(mes), max(mes) from gold.contexto_macro")
            g2 = cur.fetchone()
            # rastreabilidade: todo bronze_id das fatos existe na bronze?
            cur.execute("""select
              (select count(*) from silver.fato_populacao f left join bronze.ibge_raw b on b.id=f.bronze_id where b.id is null),
              (select count(*) from silver.fato_pib f left join bronze.ibge_raw b on b.id=f.bronze_id where b.id is null),
              (select count(*) from silver.fato_unidades_locais f left join bronze.ibge_raw b on b.id=f.bronze_id where b.id is null)""")
            orfaos = cur.fetchone()

    resultado = dict(
        tempos_s=tempos, tempo_total_s=round(sum(tempos.values()), 1), banco_bytes=tam_banco,
        tabelas=tabelas, contagens_copy=contagens,
        bronze_ibge=dict(chamadas=bi[0], json_texto_bytes=int(bi[1]), json_jsonb_bytes=int(bi[2])),
        bronze_bcb=dict(chamadas=bb[0], json_texto_bytes=int(bb[1]), json_jsonb_bytes=int(bb[2])),
        gold_indicadores=dict(linhas=g1[0], com_pib_pc=g1[1], com_cresc_estrutural=g1[2], com_cresc_recente=g1[3], interpolados=g1[4]),
        gold_macro=dict(linhas=g2[0], selic=g2[1], cambio=g2[2], ipca=g2[3], ipca12=g2[4], de=str(g2[5]), ate=str(g2[6])),
        orfaos_bronze=dict(populacao=orfaos[0], pib=orfaos[1], unidades=orfaos[2]),
    )
    SAIDA.write_text(json.dumps(resultado, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print("ok", flush=True)


if __name__ == "__main__":
    main()
