# Checklist de entrega — Tech Challenge Fase 3

Rode esta lista antes de submeter. Itens do edital marcados com **(edital)**.

## AWS (edital)

- [x] Bucket S3 criado com o CSV (versão LF) em `raw/bank_churn/` **(edital)**
- [x] Banco `churn_db` e tabela `clientes` criados no Athena **(edital)**
- [x] Query de validação: 10.000 linhas e 0 nulos em todas as colunas
- [x] Queries 01–10 rodadas no Athena e números iguais a `results/metrics/respostas_referencia.md` **(edital)**
- [x] Extras rodados (11, 12 Parquet, 13) — opcional
- [x] Prints salvos em `docs/evidencias/` (01 bucket S3, 02 banco/tabela Athena, 03 query, 04 Parquet, 05 Glue) **(edital)**
- [x] Apresentação regerada com os prints (sem quadro "PENDENTE") e PDF reexportado

## Vídeo (edital, máx. 5 min)

- [ ] Mostra o bucket S3 com o dataset
- [ ] Mostra o banco/tabela criados no Athena
- [ ] Mostra o código SQL das queries
- [ ] Duração ≤ 5:00 e áudio audível
- [ ] Link abre sem pedir permissão (janela anônima)

## Apresentação (edital)

- [x] Resposta e interpretação para as 10 perguntas
- [x] Em PDF (`docs/apresentacao_executiva.pdf`)
- [x] Gráficos com rótulos, fonte SQL indicada em cada slide
- [x] Conclusões e recomendações de negócio

## Repositório

- [x] `sql/` com um arquivo por pergunta e comentário da pergunta no topo
- [x] `README.md` com identificação, arquitetura, respostas e como reproduzir
- [x] Nenhum dataset nem credencial AWS commitados
- [x] Repositório **público** — confirmado sem login (HTTP 200)
- [ ] `submissao/entrega.json` com o link do vídeo e PDF gerado
- [ ] PDF de submissão enviado na plataforma FIAP
