# Método de ensino dos episódios: revisão (dezembro de 2026)

Revisão feita com os princípios da skill *teach* (zona de desenvolvimento proximal, fluência vs. retenção,
prática de recuperação, espaçamento, retorno imediato) e com o seu retorno depois de jogar o episódio 1.

## O que já está certo

- **Cada episódio tem uma estrutura nova só** ("I need to") e um conectivo ("and"). Isso cabe na memória de trabalho.
- **As perguntas vêm de dentro da história**, de alguém que precisa da resposta. Isso dá motivo para aprender.
- **Erro não pune.** A dica do Bento aparece e a pessoa tenta de novo.
- **O Reset da Kai é prática de recuperação**: puxar da memória o que você viu antes. Estudos com vocabulário de
  segunda língua mostram que recuperar espaçado no tempo retém mais do que repetir tudo de uma vez
  ([dissertação da Michigan State, 2020](https://d.lib.msu.edu/etd/48649/FULL_TEXT/view);
  [revisão na Nature Reviews Psychology, 2022](https://www.nature.com/articles/s44159-022-00089-1)).

## O que mudou agora (por causa do seu retorno)

1. **A primeira resposta livre estava difícil para quem sabe pouco.** Agora toda resposta livre tem
   **"Me dá uma ajuda"**, que mostra um molde ("Pão de queijo is a ___. People eat it ___.") e peças em inglês para
   tocar e encaixar. A pessoa ainda monta a frase, mas não trava na página em branco.
   Resposta livre sem nenhum apoio só fica para depois do episódio 5, quando o molde já foi treinado.
2. **Ouvir antes de ler.** Algumas falas agora aparecem como "Ouça primeiro" e o texto só surge quando você pede.
   Também há a opção **"Só ouvir"** para o episódio inteiro. A pesquisa sobre apoio escrito na escuta indica que
   palavras-chave durante o áudio ajudam e a transcrição completa ajuda mais quando vem antes, por isso o texto
   fica disponível com um toque, em vez de sumir de vez
   ([Washington State, 2015](https://rex.libraries.wsu.edu/esploro/outputs/doctoral/THE-EFFECT-OF-WRITTEN-SCAFFOLDS-ON/99900581838701842);
   [JALT, 2024](https://legacy.jalt.org/jalt.org/system/files/The%20Listening%20Post%202-1%20%20FINAL%20July%202024/index.pdf)).
3. **A correção agora é honesta sobre o que olha.** Depois de aceitar, ela mostra o que reconheceu na sua frase.
4. **A voz sai junto com o texto** (as falas da cena carregam antes).

## Como a correção funciona hoje (sem IA)

Não há uma IA lendo a sua resposta. Cada pergunta tem regras escritas no roteiro:

- a estrutura do episódio ("I need to" seguido de um verbo), ou
- pelo menos uma palavra-chave (cheese, bread, snack...), e
- não pode estar em português.

Isso é rápido, grátis e funciona offline, mas tem dois limites: aceita frases com erro de gramática se tiverem as
peças certas, e recusa respostas boas que usem palavras que o roteiro não previu. Para uma correção de verdade
seria preciso chamar um modelo de IA a cada resposta, o que tem custo por uso. Fica como decisão para depois.

## Regra de progressão para os próximos episódios (pedir ao ChatGPT junto com cada lote)

| Episódios | Falas "ouça primeiro" | Ajuda nas respostas livres |
|---|---|---|
| 1 a 3 | 4 a 6 falas curtas por episódio | molde + peças em todas |
| 4 a 8 | 1 cena inteira por episódio | molde + peças; sem peças no Reset |
| 9 a 15 | metade das falas | só o molde |
| 16 a 30 | só ouvir, texto sob pedido | sem ajuda; dica só depois de errar |

Também valem para todos os episódios:

- **Perguntas de múltipla escolha com opções do mesmo tamanho.** A resposta certa não pode ser a única frase
  completa, e a posição dela varia.
- **Revisão espaçada:** cada Reset da Kai retoma moldes de 1, 3 e 7 episódios atrás, não só do anterior.
- **Perguntas do dia** (já escritas no roteiro) chegam em horários diferentes: é a próxima peça a construir.

## Regras das tarefas (a partir de dezembro de 2026, valem para todos os episódios)

O aluno (nível 4 de 10) contou que as tarefas pareciam de um nível acima, chegavam sem aviso, às vezes não dava para entender o que responder, e algumas cobravam memória do episódio. Daí estas regras. Os testes em `src/content/episodes/episodes.test.ts` conferem as que dá para conferir.

1. **Preparo antes de toda tarefa.** Toda tarefa (escolha, montar frase ou escrever) vem logo depois de um cartão `prep` ou de outra tarefa. O cartão diz em português o que fazer, mostra o molde e dá um exemplo com tradução e áudio. O exemplo nunca é a própria resposta.
2. **Escada de dificuldade.** Um molde novo passa por: reconhecer (escolha) → montar com peças (`order`) → completar → escrever livre. Escrita livre nunca é o primeiro contato com um molde.
3. **A regra antes do teste.** Na primeira vez que o molde aparece, o cartão de preparo funciona como uma mini aula particular. A Aula particular do fim fica como revisão.
4. **Pergunta sempre traduzida.** A pergunta do personagem aparece em inglês com a tradução embaixo, e a moldura da resposta ("Responda assim: I want to ___") fica visível desde o começo.
5. **Sem cobrar memória.** Se a resposta depende de algo dito antes, a tarefa traz `recall` com essas falas e o áudio delas.
6. **Ninguém trava.** Depois de dois erros aparece a resposta (escolha e peças), ou a resposta modelo com "Copiar esta resposta" (escrita).
7. **Objetos ilustrados.** Quando a conversa gira em torno de um objeto, a fala ganha `show: "<id>"` e o objeto aparece desenhado sobre o palco, com as peças rotuladas em inglês (toque para ouvir). Os desenhos são feitos com o kit isométrico do anatomy em `scripts/props/build.mjs`. Para um objeto novo: desenhe a figura ali, rode `node scripts/props/build.mjs` e grave as palavras das peças em `public/audio/ep00` com `scripts/kokoro_lines.py`. Cuidado para o objeto não entregar a resposta de um ditado.
