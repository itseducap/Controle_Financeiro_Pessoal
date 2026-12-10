# Orbit — dashboard financeiro

Interface em Nuxt 4, Vue 3 e TypeScript baseada em `Orbit_Finance_Dashboard.svg`.
O Django autentica o usuário e armazena lançamentos, metas e orçamentos. O Nuxt
consulta os dados por meio das rotas `/api/`.

## Executar

Configure e inicie o Django conforme o [README do projeto](../README.md).
O frontend requer Node.js 20.19+ e npm. Dentro desta pasta:

```powershell
npm ci
npm run dev
```

Abra `http://127.0.0.1:3000` e entre com as credenciais criadas no Django.
O Nuxt está fixado em 4.5.2 e os scripts usam Node 22.23.2,
instalado como dependência local de desenvolvimento. Isso permite usar as correções
atuais do framework sem alterar o Node global da máquina. Durante a primeira instalação
com Node 20, o npm pode mostrar avisos de engine até instalar o runtime local.
O `package-lock.json` registra as versões; `npm ci` reproduz essa instalação.
Prefira os comandos `npm run ...`, que disponibilizam o runtime local automaticamente.

## Organização

| Local                             | Responsabilidade                                                            |
| --------------------------------- | --------------------------------------------------------------------------- |
| `app/app.vue`                     | Composição dos painéis, navegação e abertura dos diálogos.                  |
| `app/components/`                 | Componentes visuais e formulários com contratos tipados de props e eventos. |
| `app/composables/useDashboard.ts` | Estado reativo, consultas e operações da API.                               |
| `app/utils/api.ts`                | Requisições JSON e tratamento do token CSRF.                                 |
| `app/types/finance.ts`            | Tipos compartilhados da interface.                                          |
| `app/utils/format.ts`             | Formatação de dinheiro, datas e progresso.                                  |
| `app/assets/css/main.css`         | Tokens do SVG, estilos organizados por região e regras responsivas.         |
| `tests/dashboard.spec.ts`         | Cenários do protótipo anterior, com dados fictícios.                        |

## Decisões de implementação

- Os componentes de painel recebem dados por props e emitem intenções por eventos.
  O composable mantém o estado dos painéis em sincronia com a API.
- Valores monetários são inteiros em centavos. A conversão para reais ocorre na
  apresentação ou na entrada dos formulários, evitando somar valores decimais em reais.
- A tipografia Manrope é servida localmente pelo pacote `@fontsource/manrope`.
  Ícones e gráfico são vetores locais, sem serviços externos durante o uso da página.
- O texto em inglês e a formatação `R$ 24,680.00` reproduzem o SVG. Para localizar a
  interface, centralize as mensagens e ajuste os formatadores em `utils/format.ts`.
- `ssr: false` mantém o frontend como SPA. `npm run generate` exporta os arquivos
  estáticos em `.output/public` para o Django servir junto com a API.
- O CSS usa variáveis de tema e breakpoints em 1250, 1000 e 700px. Em telas pequenas,
  os painéis se empilham, a navegação pode ser expandida e a tabela tem rolagem própria.
- Os diálogos nativos gerenciam foco e Escape. Há navegação por teclado, link para
  pular o menu, rótulos acessíveis e suporte à preferência por movimento reduzido.

## Interações disponíveis

- Busca por nome ou categoria, inclusive com o atalho `Ctrl/Cmd + K`.
- Alternância de períodos do gráfico e expansão da lista de transações.
- Barras de fluxo de caixa com ampliação suave e tooltip por receita/despesa.
- Segmentos e linhas do orçamento com realce de espessura e tooltip com gasto, limite e percentual.
- Cadastro de receita ou despesa, atualizando saldo, orçamento e gráfico.
- Criação de metas e edição dos limites de orçamento.
- Consulta das contas e janelas informativas de notificações e configurações.

O período de referência inicial é o mês atual. O Django registra lançamentos na
conta padrão com a data do dia e calcula os saldos, os valores do gráfico e o
orçamento. Os botões do gráfico alteram a escala da série. O indicador “Net cash flow”
continua mostrando o resultado do mês de referência. Metas acompanham o progresso
da economia sem movimentar o saldo das contas.

### Interações dos gráficos

Passe o mouse, navegue com Tab ou toque em uma barra para consultar seus dados.
Enter e Espaço também abrem a dica; Escape, toque fora, rolagem ou redimensionamento
a fecham. É possível mover o ponteiro da barra para o tooltip sem perder a informação.
Trocar o período fecha a dica anterior. Valores zero continuam consultáveis pelo teclado,
sem uma área invisível de hover. O mouse ativa somente a barra colorida, não as margens
ao redor nem a parte vazia do trilho do orçamento.

`ChartTooltip.vue` centraliza a apresentação e limita o posicionamento ao viewport.
`useChartTooltip.ts` reúne os eventos e sua limpeza. Cada gráfico resolve a seleção
por identificador nos dados reativos, evitando valores desatualizados. As transformações
ocorrem nos elementos visuais internos, mantendo estável o layout. A área do mouse acompanha
o preenchimento visível. A transição usa 300 ms com desaceleração gradual: crescimento de 4%
no fluxo de caixa e de 15% apenas na espessura do orçamento (aproximadamente 0,6 a 1,2 px).
Ao sair da barra, o tamanho retorna suavemente mesmo que a dica permaneça aberta para leitura.
A animação respeita `prefers-reduced-motion`; o realce e as informações continuam disponíveis.
Cada barra reúne os valores retornados pela API para o intervalo correspondente.

## Verificar

```powershell
npm run typecheck
npm run build
npm run format:check
```

Os cenários Playwright existentes ainda esperam os dados fixos do protótipo anterior.
Consulte o [plano da API](../DJANGO_API_PLAN.md) para os contratos usados na integração.
