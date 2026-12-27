# EpiScope 360 — Security, Privacy & Licensing Report

- **WHO COVID-19 Global Data**: Publicly redistributed under **CC BY 4.0** (https://data.who.int/about/data/terms-and-conditions). Attribution included; no endorsement implied.
- **World Bank `SP.POP.TOTL`**: Publicly redistributed under **CC BY 4.0** (https://datacatalog.worldbank.org/public-licenses).
- **Privacy / PII**: Zero personal identifiable information (PII), patient records, or restricted clinical datasets. Aggregate country/week counts only.
- **Credentials & Secrets**: Zero API keys, tokens, `.env` files, or private configurations committed. Automated secret-pattern scan included in GitHub Actions CI.
- **Local Paths**: Zero hardcoded `C:/Users/...` paths remain inside `tableau/EpiScope_360_FINAL.twb`.
- **Backup Isolation**: Local recovery copies in `backups/` and scratch DuckDB files are excluded via `.gitignore`.
