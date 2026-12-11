# Como publicar este portfólio no GitHub

## Nome sugerido do repositório

`br.com.qa.sjrc.portifolio`

## Descrição (campo "About" do GitHub)

> Portfólio de QA Sênior / SDET — automação de testes com Selenium WebDriver, Cypress, Pytest, JUnit e Rest Assured, testes de performance com JMeter, testes de API, BDD com Cucumber, Java, Python, AWS e CI/CD.

## Topics sugeridos

`qa-automation`, `selenium`, `cypress`, `pytest`, `jmeter`, `sdet`, `test-automation`, `rest-assured`, `bdd`, `performance-testing`, `api-testing`, `cucumber`, `java`, `python`, `aws`

## Passo a passo

1. **Criar o repositório** em https://github.com/new com o nome `br.com.qa.sjrc.portifolio`, público, **sem** README inicial (este projeto já tem um).
2. **Enviar o código** (nesta pasta, já com `git init` feito):
   ```bash
   git add .
   git commit -m "Portfolio QA/SDET: Selenium, Cypress, Pytest API, JMeter e BDD"
   git branch -M main
   git remote add origin https://github.com/saviojrc/br.com.qa.sjrc.portifolio.git
   git push -u origin main
   ```
3. **Preencher o "About"**: na página do repositório, clicar na engrenagem ao lado de *About*, colar a descrição acima e adicionar os topics da lista.
4. **Ativar o GitHub Pages**: *Settings → Pages → Source: Deploy from a branch → Branch: `main`, pasta `/docs`*. A página fica em `https://saviojrc.github.io/br.com.qa.sjrc.portifolio/`.
5. **Conferir o CI**: na aba *Actions*, o workflow `CI - Portfolio QA` deve ficar verde (testes de API + validação da estrutura).
6. **Divulgar**: adicionar o link do repositório e do GitHub Pages ao LinkedIn (https://www.linkedin.com/in/sávio-jailson-rodrigues-costa) — campo de contato/site e um post de apresentação do portfólio.
