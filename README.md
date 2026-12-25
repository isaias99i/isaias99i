# isaias99i — Automação de Perfil & Contador de Experiência

## Objetivo

Repositório de automação responsável por manter e recalcular mensalmente o tempo acumulado de experiência em engenharia de software (desde `02/2022`, fuso `BRT / UTC-3`), atualizando de forma determinística os marcadores documentais e o cabeçalho vetorial SVG.

## Tecnologias & Arquitetura

- **Motor de Cálculo (`scripts/update_experience.py`):** script Python `3.12` *zero-dependency* (biblioteca padrão `datetime`, `pathlib`, `re`) que calcula anos e meses completos a partir de `2022-02`, suporta data de referência determinística via variável `EXPERIENCE_REFERENCE_YM` (`YYYY-MM`) e atualiza de forma idempotente:
  - marcadores `<!-- EXP_PT -->` / `<!-- EXP_EN -->` e badge dinâmica Shields.io nos documentos Markdown (`README.md`, `docs/CURRICULO_PT.md`, `docs/RESUME_EN.md`);
  - nó SVG `id="exp-headline"` no banner vetorial `assets/banner.svg`.
- **Automação Mensal (`.github/workflows/update-experience.yml`):** workflow agendado via GitHub Actions (`cron: '0 6 1 * *'` — dia 1º de cada mês às `03:00 BRT`, além de `workflow_dispatch`) que executa o recálculo e realiza commit automático apenas quando há alteração efetiva no contador.

## Modo de Uso

### Setup e Variáveis de Ambiente
O projeto não requer pacotes de terceiros nem arquivo `.env` / `.env.example`. Para simular uma competência específica localmente, defina opcionalmente `EXPERIENCE_REFERENCE_YM`:

```powershell
# Execução com data atual em BRT (UTC-3)
python scripts/update_experience.py

# Simulação determinística de uma data de referência (YYYY-MM)
$env:EXPERIENCE_REFERENCE_YM = "2026-12"
python scripts/update_experience.py
Remove-Item Env:EXPERIENCE_REFERENCE_YM
```

### Verificação de Idempotência
```powershell
python scripts/update_experience.py
git status --short
```

## Resultados Reais

- **Duração calculada e sincronizada:** <!-- EXP_PT -->4 anos e 10 meses<!-- /EXP_PT --> (<!-- EXP_EN -->4 years and 10 months<!-- /EXP_EN -->) desde `02/2022`.
- **Pegada enxuta:** `7` arquivos rastreados no Git (`scripts/update_experience.py`, workflow mensal, `2` ativos SVG em `assets/` e `2` documentos em `docs/`), `0` dependências externas em `pip` e execução local em `< 100 ms` com escrita idempotente (`changed=[]` em reexecuções no mesmo mês).
