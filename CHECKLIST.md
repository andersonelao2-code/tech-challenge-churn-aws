# Checklist de entrega — Tech Challenge Fase 3

Rode esta lista antes de submeter. Itens do edital marcados com **(edital)**.

## AWS (edital)

- [ ] Bucket S3 criado com o CSV (versão LF) em `raw/bank_churn/` **(edital)**
- [ ] Banco `churn_db` e tabela `clientes` criados no Athena **(edital)**
- [ ] Query de validação: 10.000 linhas e 0 nulos em todas as colunas
- [ ] Queries 01–10 rodadas no Athena e números iguais a `results/metrics/respostas_referencia.md` **(edital)**
- [ ] Extras rodados (11, 12 Parquet, 13) — opcional
- [ ] Prints salvos em `docs/evidencias/` (01_bucket_s3, 02_athena_banco_tabela, 03_athena_query) **(edital)**
- [ ] Apresentação regerada com os prints (sem quadro "PENDENTE") e PDF reexportado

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
- [ ] Repositório **público** — confirmado em janela anônima
- [ ] `submissao/entrega.json` com o link do vídeo e PDF gerado
- [ ] PDF de submissão enviado na plataforma FIAP
