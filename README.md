# ai-starter-kit

Base de tooling de IA para novos projetos. Este repositório **não contém
código** — sem `src/`, `test/` ou devcontainer. Ele traz só a configuração do
Claude Code:

| Arquivo                | Função                                                              |
| ---------------------- | ------------------------------------------------------------------- |
| `.claude/settings.json` | Declara o marketplace `my-skills` e habilita o plugin `workflow`.   |
| `AGENTS.md`            | Instruções canônicas do projeto, com placeholders a preencher.      |
| `CLAUDE.md`            | Integração do Claude Code: importa o `AGENTS.md`.                   |
| `docs/standards/`      | Padrões de código agnósticos (geral, backend, frontend, REST, banco). |

## Este repositório não é autossuficiente

Ele é uma camada que se **combina** com outra base, não a substitui. Para um
projeto .NET/Azure Functions, a base de código vem do
[limaj-framework](https://github.com/limajsolutions/limaj-framework)
(`template-backend/`), e o conteúdo deste repositório é copiado por cima. Para
outras stacks, este repositório é o ponto de partida e você traz a stack.

## Fluxo de uso

### Projeto novo usando limaj-framework (.NET/Azure Functions)

```bash
git clone https://github.com/limajsolutions/limaj-framework.git
cp -r limaj-framework/template-backend <Produto>
cd <Produto> && rm -rf .git && git init -b main

```

Then copy the kit into the product, from the product folder. The block copies
nothing when one of the paths already exists, so it never overwrites your files
or nests a directory. In that case, merge by hand.

```bash
git clone https://github.com/thalleslima8/ai-starter-kit.git /tmp/ai-base
KIT=/tmp/ai-base
conflict=
[ -f "$KIT/AGENTS.md" ] || { echo "No AGENTS.md in $KIT: update that clone"; conflict=yes; }
for path in AGENTS.md CLAUDE.md .claude/settings.json docs/standards docs/ai-dev-v2.md; do
  if [ -e "$path" ] || [ -L "$path" ]; then echo "Already exists: $path"; conflict=yes; fi
done
if [ -n "$conflict" ]; then
  echo "Nothing was copied. Merge by hand."
else
  mkdir -p .claude docs
  cp "$KIT/.claude/settings.json" .claude/settings.json
  cp "$KIT/AGENTS.md" "$KIT/CLAUDE.md" .
  cp -r "$KIT/docs/standards" docs/standards
  cp "$KIT/docs/ai-dev-v2.md" docs/ai-dev-v2.md
fi
# preencher os placeholders do AGENTS.md (camadas e identidade vêm do
# CLAUDE.md do limaj-framework; Segurança e Migrations são do produto —
# ver comentário dentro do arquivo) e seguir o rename Template→Produto
# documentado no README do limaj-framework
```

### Projeto novo em outra stack (sem limaj-framework)

```bash
git clone https://github.com/thalleslima8/ai-starter-kit.git <Produto>
cd <Produto> && rm -rf .git && git init -b main
rm -rf docs/epics tests CHANGELOG.md .github/workflows/template-checks.yml   # histórico, testes e CI do kit, não do produto
# preencher AGENTS.md do zero para a stack real
# substituir este README.md pelo README do projeto
```

### Em ambos os casos, dentro do projeto

```bash
code . && claude
```

```
/plugin marketplace add thalleslima8/my-skills
/plugin install workflow@my-skills
# opcional, só em projeto .NET/EF Core:
/plugin install dotnet@my-skills
```

O `.claude/settings.json` já declara o marketplace e habilita o `workflow`, então
ao abrir o projeto e confiar na pasta o Claude Code oferece a instalação. Os
comandos `/plugin` acima são o caminho manual equivalente.

> `extraKnownMarketplaces` só vale depois que você confia na pasta do projeto.
> Antes disso o marketplace não é carregado e nenhum plugin é instalado.

### Plugin opcional: `dotnet`

O `settings.json` deste repositório **não** habilita `dotnet@my-skills`, porque
ele é específico de stack e só faz sentido depois de saber se o projeto usa
EF Core. Se usar, escolha um dos dois caminhos:

- rodar `/plugin install dotnet@my-skills`, ou
- adicionar a linha ao `enabledPlugins` do `.claude/settings.json` do projeto:

```json
"enabledPlugins": {
  "workflow@my-skills": true,
  "dotnet@my-skills": true
}
```

## Onde vivem commands, agents e skills

Os commands, agents e skills do Claude Code (`analyst`, `arquiteto`, `flow`,
`spike`, `qa`, `infra` e as skills de teste, review e commit) **não vivem
aqui**. Eles ficam em
[thalleslima8/my-skills](https://github.com/thalleslima8/my-skills) e chegam a
este ou a qualquer projeto apenas via `/plugin install`. Não adicione arquivos
de command, agent ou skill a este repositório — a mudança deve ser feita no
`my-skills`.

## Optional v2 workflows

For the optional specification-driven workflows of my-skills `2.0.0` in Claude
Code, see the [v2 guide](docs/ai-dev-v2.md). The legacy setup above keeps
working. If the project already has its own `CLAUDE.md`, do not overwrite it
with the commands above: see the onboarding guide.

Limitations: Claude Code is the only natively validated harness, GitHub Copilot
is **DEFERRED — NOT VALIDATED**, and the guide lists the accepted limitations of
the release. Changes are listed in the [changelog](CHANGELOG.md).
