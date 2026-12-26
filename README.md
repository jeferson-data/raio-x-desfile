# Raio-X do Desfile: Bateria
Análise das notas e justificativas do quesito bateria no Carnaval de Porto Alegre.

## Perguntas
- Em que momento do desfile surgem os problemas (bossa, retomada, recuo)?
- Quais naipes são mais citados?
- O que cada bateria pode ajustar nos ensaios?

## Fluxo
Folhas dos jurados (imagens) → transcrição revisada → base Excel → script → Power BI

## Como rodar
    pip install -r requirements.txt
    python src/analise.py dados/exemplo/base_exemplo.xlsx

Com os dados reais (locais): `python src/analise.py`

## Privacidade
A base real fica fora do Git por padrão. Para rodar no GitHub Actions, envie-a somente a um repositório privado.

## Próximos passos
- [x] Grupo Ouro 2026
- [ ] Validar categorias com um mestre de bateria
- [ ] Grupo Prata e Bronze 2026
- [ ] Painel no Power BI
- [ ] Carnaval 2027
