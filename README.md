# Checklist ENEM 2027 · Plataforma de Estudos

Plataforma local de estudos baseada no PDF **Checklist ENEM 2027 – Plataforma Assaad**. Reúne as 10 matérias, os 167 conteúdos e os 978 tópicos na mesma ordem do PDF, com links para videoaulas, material didático, exercícios e provas, progresso salvo automaticamente em CSV usando **Python + Flask + pandas**, cronograma semanal editável e calendário de estudos alimentado automaticamente pelas conclusões.

## Como usar

1. (Opcional) Instale as dependências, caso ainda não estejam instaladas:

   ```powershell
   python -m pip install -r requirements.txt
   ```

2. Dê um duplo clique em **`iniciar.bat`**.

   O script primeiro executa `atualizar.bat`, que verifica e baixa atualizações do GitHub quando a pasta é um clone Git (veja [Atualizações automáticas](#atualizações-automáticas)). Em seguida inicia o servidor local e abre o navegador em `http://127.0.0.1:5050/`. Para encerrar, pressione `Ctrl+C` na janela do terminal.

   Também é possível iniciar manualmente:

   ```powershell
   python -X utf8 app.py --open      # inicia e abre o navegador
   python -X utf8 app.py             # inicia sem abrir o navegador
   python -X utf8 app.py --port 5080 # usa outra porta
   python -X utf8 app.py --lan --open # libera o acesso pelo celular na mesma rede
   ```

   Se a porta padrão (5050) estiver ocupada, o programa tenta as portas seguintes. Se o próprio app já estiver rodando, ele apenas abre o navegador na instância existente.

> A internet é opcional para usar o checklist: ela é necessária para abrir os links externos (YouTube e ENEM Wiki) e é usada, sem bloquear a inicialização, para verificar e baixar atualizações do projeto.

## Abrir no celular

O jeito mais simples é deixar o celular e o computador na **mesma rede Wi-Fi**:

1. No computador, dê um duplo clique em **`iniciar_celular.bat`**.
2. O terminal mostra um ou mais endereços parecidos com `http://192.168.x.x:5050/` (o IP do seu PC na rede).
3. Abra esse endereço no navegador do celular. A tela é a mesma do computador e o progresso continua salvo nos CSVs do PC — celular e computador compartilham os mesmos dados.
4. Se o Windows perguntar se o Python pode acessar a rede, marque **Redes privadas** e clique em **Permitir acesso**. O computador precisa ficar ligado com a janela do servidor aberta; se o celular não conectar, confira se o Wi-Fi do PC está como rede privada e libere o Python no Firewall do Windows.

Também dá para iniciar manualmente:

```powershell
python -X utf8 app.py --lan --open                     # aceita conexões da rede local
python -X utf8 app.py --host 192.168.x.x --port 5050   # escuta só em um endereço específico
```

- O modo normal (`iniciar.bat`) continua aceitando conexões apenas do próprio computador (`127.0.0.1`).
- **Atenção**: o app não tem login nem senha. Enquanto o modo celular estiver ativo, qualquer aparelho conectado à mesma rede que souber o endereço consegue ver e alterar o progresso. Use só em rede confiável e feche o terminal (`Ctrl+C`) quando terminar.
- Se já houver uma instância aberta só no computador, feche-a antes de abrir o `iniciar_celular.bat`; o script avisa caso isso aconteça.
- **Fora de casa**: a opção mais privada é instalar uma VPN como o **Tailscale** no PC e no celular (mesma conta). Com o `iniciar_celular.bat` ativo, o IP `100.x.x.x` do PC aparece na lista de endereços do terminal; abra `http://<IP-Tailscale-do-PC>:5050/` no celular. Evite expor o servidor diretamente na internet aberta sem autenticação.

## O que a plataforma oferece

- **10 abas de matérias** (Matemática, Física, Química, Biologia, História, Geografia, Filosofia, Sociologia, Linguagens e Redação), com progresso individual em cada aba.
- **167 conteúdos** na ordem do PDF, cada um com:
  - **4 ações de estudo**: Videoaula, Material didático, Exercícios e Provas;
  - **tópicos** exatamente como no checklist (978 no total);
  - **marcação individual** de cada ação e de cada tópico;
  - botão **“Marcar conteúdo inteiro”**, que marca (ou desmarca) todos os itens do conteúdo de uma vez;
  - selo de conclusão (**Não iniciado → Em andamento → Concluído**) — o conteúdo é considerado concluído quando todos os seus itens estão marcados.
- **Progresso geral, por matéria e por conteúdo**, atualizado a cada marcação.
- **Busca** por título ou tópico dentro da matéria ativa (ignora acentos e maiúsculas).
- **Filtros**: Todos, Pendentes e Concluídos, com contadores.
- **Recolher / expandir** conteúdos individualmente ou todos de uma vez.
- **Cronograma semanal** no botão **Cronograma**: escolha, para cada dia da semana, quais matérias pretende estudar. É um guia flexível — você continua livre para marcar conteúdos de qualquer matéria em qualquer dia.
- **Calendário de estudos** estilo GitHub com os últimos 12 meses: cada dia é um quadradinho e recebe automaticamente as cores das matérias estudadas naquele dia (ex.: Matemática azul + Química roxo = dia com as duas cores). Não é preciso marcar dias manualmente.
- **Detalhes do dia**: passe o mouse ou foque um dia no calendário para ver as matérias e quantidades; clique para ver os conteúdos concluídos e pular direto para o cartão correspondente no checklist. O calendário mostra totais do período, matérias estudadas e sequência atual de dias.
- **Zerar progresso** com confirmação (limpa também o histórico do calendário; o cronograma semanal é preservado).
- Layout responsivo, navegação por teclado e suporte a leitores de tela.

### Origem dos links

| Ação | Origem |
| --- | --- |
| Videoaula | Link do YouTube indicado no PDF (121 conteúdos). Nos 46 conteúdos sem indicação, o botão abre uma **busca no YouTube** e isso é sinalizado no cartão. |
| Material didático | Artigo do ENEM Wiki correspondente ao conteúdo (incluindo artigos divididos em partes e complementares). Em **Redação**, que não tem artigos próprios no site, são usados materiais relacionados de Linguagens, com aviso visível. Em **Literatura**, são reunidos os 9 artigos de movimentos literários. |
| Exercícios | Lista específica do ENEM Wiki quando existe; caso contrário, banco de questões filtrado por disciplina e conteúdo. Em alguns casos, lista + banco complementar. |
| Provas | Página de provas do ENEM Wiki filtrada por área (`matematica`, `natureza`, `humanas` ou `linguagens`). |

Todos os links abrem em uma nova aba. As observações (fallbacks, materiais complementares e relacionados) aparecem no próprio cartão.

## Como o progresso é salvo

Cada ação ou tópico é um **item** (668 ações + 978 tópicos = **1.646 itens**). O estado é gravado em **`data/progress.csv`** com pandas, uma linha por item:

| Coluna | Descrição |
| --- | --- |
| `content_id` | Identificador estável do conteúdo (ex.: `mat-geometria-espacial`) |
| `part` | Item: `action:videoaula`, `action:material`, `action:exercicios`, `action:provas` ou `topic:0`, `topic:1`… |
| `done` | `True` ou `False` |
| `updated_at` | Data/hora ISO da última marcação como concluído (vazio quando `False`) |

- A gravação é feita a cada clique, com escrita atômica (arquivo temporário + substituição) e trava de concorrência.
- A interface atualiza de forma otimista: se o servidor não responder, a marcação é revertida e um aviso é exibido.
- Se o CSV estiver corrompido, ele é movido para `data/progress.csv.corrompido` e um novo é criado.
- Para começar do zero, use o botão **Zerar progresso** no rodapé (ou apague `data/progress.csv` com o servidor parado).

## Cronograma semanal e calendário de estudos

Os dois recursos ficam no botão **Cronograma** (ao lado das abas das matérias):

- **Cronograma semanal** (`data/schedule.csv`): tabela com as 10 matérias nas linhas e os 7 dias da semana nas colunas. Clique/toque nas células para planejar ou remover uma matéria daquele dia. O painel destaca o dia de hoje e lista o que está planejado para ele. O botão **Limpar cronograma** apaga todo o planejamento após confirmação. O cronograma não bloqueia nada no checklist.
- **Calendário de estudos** (`data/activity.csv`): grade dos últimos 12 meses. Cada conclusão de ação ou tópico registra automaticamente um evento com data, matéria, conteúdo e item. O quadradinho do dia é preenchido com as cores de todas as matérias estudadas naquele dia, na ordem canônica das matérias. Dias sem estudo aparecem em cinza; dias futuros ficam vazados.
- **Histórico**: desmarcar um item no checklist não apaga o que já foi registrado no calendário naquele dia, então o calendário funciona como histórico do que foi feito. Se `activity.csv` ainda não existir (por exemplo, ao atualizar de uma versão anterior), o histórico é reconstruído a partir da coluna `updated_at` dos itens concluídos em `progress.csv`.
- **Zerar progresso** limpa o progresso e também o histórico do calendário, mas preserva o cronograma semanal. O cronograma só é apagado pelo botão **Limpar cronograma**.

| Arquivo | Colunas | Conteúdo |
| --- | --- | --- |
| `data/progress.csv` | `content_id, part, done, updated_at` | Estado atual de cada item do checklist |
| `data/activity.csv` | `date, subject, content_id, part, at` | Histórico de conclusões por dia (alimenta o calendário) |
| `data/schedule.csv` | `weekday, subject` | Matérias planejadas por dia (`seg`…`dom`) |

Os três arquivos são gravados com pandas e escrita atômica; se algum CSV estiver corrompido, ele é movido para `data/<arquivo>.corrompido` e recriado.

## Atualizações automáticas

Quem usa o projeto como **clone Git** recebe as novidades sem precisar baixar nada manualmente:

```powershell
git clone https://github.com/papelpexe/Estudar.git
cd Estudar
```

- **Ao abrir (`iniciar.bat` → `atualizar.bat`)**: o script confere se a pasta é um clone Git, executa `git pull --ff-only` na branch atual e mostra o que mudou. Se `requirements.txt` tiver mudado no intervalo, roda `python -m pip install -r requirements.txt`. Se não houver internet, Git instalado, ou se houver alterações locais conflitantes, ele apenas avisa e inicia a versão local normalmente, sem apagar nada.
- **Aviso na interface**: ao carregar, a página consulta `GET /api/update`. Se o último commit do GitHub estiver à frente do commit local, aparece uma faixa verde **“Atualização disponível no GitHub”** com a mensagem do commit e um link para ver as mudanças. Para aplicar, feche o servidor com `Ctrl+C` e abra `iniciar.bat` de novo — o `atualizar.bat` baixa a atualização e o servidor já sobe na versão nova. O aviso pode ser dispensado e não volta para o mesmo commit.
- **Sem interferência no progresso**: `data/progress.csv`, `data/activity.csv` e `data/schedule.csv` estão no `.gitignore`, então o `git pull` não os toca. Seus dados de estudo continuam intactos.
- **API do GitHub**: a checagem usa apenas as rotas públicas `commits/main` e `compare` (tempo limite de 4 s, cache de 15 min; falhas ficam em cache por 3 min e são ignoradas pela interface). Nenhum dado seu é enviado.
- **Quem baixou um ZIP** não tem a pasta `.git` e não recebe atualização automática; nesse caso, clone o repositório ou baixe uma versão nova. A ausência do Git também é detectada e tratada sem erro.
- **Ao publicar uma atualização**: basta `git add`, `git commit` e `git push` na branch `main`. Na próxima abertura, os clones baixam a versão nova; quem estiver com o app aberto vê o aviso na interface.
- Se uma atualização alterar o próprio `iniciar.bat`/`atualizar.bat`, em casos raros o Git pode não conseguir sobrescrever o arquivo em uso no Windows; nesse caso basta abrir `iniciar.bat` uma segunda vez.

## Estrutura do projeto

```text
.
├── app.py                  # servidor Flask + persistência com pandas + API + checagem de atualização
├── iniciar.bat             # chama atualizar.bat, inicia o servidor e abre o navegador
├── iniciar_celular.bat     # inicia em modo rede local (--lan) para abrir no celular
├── atualizar.bat           # baixa atualizações via git pull --ff-only (e reinstala dependências se mudarem)
├── requirements.txt
├── static/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── data/
│   ├── checklist.json      # dados gerados (matérias, conteúdos, tópicos, ações e links)
│   ├── progress.csv        # progresso (criado/atualizado automaticamente)
│   ├── activity.csv        # histórico de conclusões por dia (calendário)
│   └── schedule.csv        # cronograma semanal (matérias por dia da semana)
├── tools/
│   └── build_data.py       # gera data/checklist.json a partir de _research/
└── _research/              # scripts de extração/apoio, testes e índices do ENEM Wiki
```

## API local

| Método | Rota | Descrição |
| --- | --- | --- |
| `GET` | `/` | Interface |
| `GET` | `/api/health` | Verificação do servidor e do host de escuta (`host`) |
| `GET` | `/api/data` | Checklist completo (matérias, conteúdos, ações e links) |
| `GET` | `/api/update` | Verifica se o GitHub tem commits à frente do clone local: `{ "status": "up_to_date" \| "update_available" \| "local_ahead" \| "not_git" \| "unavailable", "update_available": bool, "current", "latest", "latest_message", "latest_date", "compare_url", "repo_url", "checked_at" }` |
| `GET` | `/api/progress` | Progresso atual: `{ "done": { "<content_id>": ["action:videoaula", ...] }, "saved_at": "..." }` |
| `POST` | `/api/progress` | Marca/desmarca item: `{ "content_id", "part", "done" }` ou conteúdo inteiro: `{ "content_id", "all": true/false }`. A resposta inclui `added` com os eventos de calendário criados. |
| `GET` | `/api/activity` | Histórico do calendário: `{ "activity": [{ "date", "subject", "content_id", "part" }], "saved_at": "..." }` |
| `GET` | `/api/schedule` | Cronograma semanal: `{ "days": { "seg": ["matematica", ...], ... }, "saved_at": "..." }` |
| `POST` | `/api/schedule` | Planeja/remove matéria: `{ "weekday", "subject", "planned": true/false }`; ou limpa tudo: `{ "clear": true }` |
| `POST` | `/api/reset` | Zera o progresso e o histórico do calendário (preserva o cronograma): `{ "confirm": true }` |

## Testes

Os testes do backend (ordem do PDF, API, validação, persistência, migração do histórico, calendário, cronograma, verificação de atualização e recuperação de CSV corrompido) rodam com arquivos temporários, sem afetar o seu progresso:

```powershell
python -X utf8 _research/test_app.py
```

## Observações e limitações

- O progresso é local e único para este computador/usuário; não há login nem sincronização.
- O ENEM Wiki pode exigir login para responder questões do banco; os links apenas abrem o filtro correspondente no site.
- O mapeamento de links foi montado a partir do PDF e do índice do ENEM Wiki na data de criação do projeto. Se um artigo ou lista mudar de endereço no site, edite o mapeamento em `tools/build_data.py` e regenere os dados.
- Para regerar `data/checklist.json` (normalmente não é necessário):

  ```powershell
  python -X utf8 tools/build_data.py
  ```

  O script usa os arquivos de `_research/` (`checklist_raw.json`, `articles.json`, `lists_index.json`, `qb_options.json`) e valida que os 167 conteúdos têm 4 ações com links `https://`, além de conferir contagens de conteúdos, tópicos e vídeos.

- O repositório versiona os scripts e os JSONs de entrada de `_research/`, mas não o PDF original nem os caches pesados de raspagem (listados no `.gitignore`). Para refazer a extração desde o PDF, coloque o arquivo em `_research/checklist-site.pdf` e rode `extract_pdf.py` e `parse_checklist.py` antes de `tools/build_data.py`.
- Os arquivos `data/progress.csv`, `data/activity.csv` e `data/schedule.csv` são dados locais de estudo: ficam fora do Git e são criados automaticamente pelo servidor ao iniciar.
